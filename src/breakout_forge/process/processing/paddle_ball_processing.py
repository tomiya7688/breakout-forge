"""Process-layer Paddle/Ball movement and collision work."""

from __future__ import annotations

from dataclasses import dataclass
from math import ceil, cos, hypot, radians, sin

from breakout_forge.contracts.gameplay import BallSnapshot, GameplaySnapshot, RectSnapshot
from breakout_forge.contracts.settings import GameplaySettings, PlayfieldSettings
from breakout_forge.process.model.board import Board
from breakout_forge.process.processing.collision import (
    BoardCollisionProcessing,
    BoardCollisionResult,
)


# {
#   Responsibility: [_Paddle: Store the paddle rectangle in playfield coordinates.]
#   Fields: [x: Left position in playfield coordinates. y: Top position in playfield coordinates. width: Paddle width. height: Paddle height.]
# }
@dataclass(slots=True)
class _Paddle:
    x: float
    y: float
    width: float
    height: float


# {
#   Responsibility: [_Ball: Store a moving ball rectangle and its velocity in playfield coordinates.]
#   Fields: [x: Current left position in playfield coordinates. y: Current top position in playfield coordinates. vx: Horizontal velocity. vy: Vertical velocity. size: Ball diameter.]
# }
@dataclass(slots=True)
class _Ball:
    x: float
    y: float
    vx: float
    vy: float
    size: float


# {
#   Responsibility: [PaddleBallProcessing: Own mutable paddle/ball state without depending on pygame]
#   Fields: [_settings: Ball and paddle motion parameters. _playfield: Playfield bounds. _board: Optional collision board. _board_collision_processing: Board collision resolver. _last_board_collisions: Board collision results from the last update. _last_paddle_hits: Paddle hit count from the last update. _paddle: Current paddle position and bounds. _balls: Active ball states.]
# }
class PaddleBallProcessing:
    """Own mutable paddle/ball state without depending on pygame."""

    # {
    #   Responsibility: [__init__: Store motion settings, board collision handling, and initial gameplay state]
    #   Action: [1: retain settings and optional board; 2: use the supplied collision resolver or create the default; 3: initialize collision counters; 4: reset paddle and ball positions]
    #   Param: [self: Processor being initialized. gameplay: Ball and paddle movement settings. playfield: Bounds used for movement and placement. board: Optional block board for collisions. board_collision_processing: Optional block-collision resolver.]
    #   Return: [None]
    # }
    def __init__(
        self,
        gameplay: GameplaySettings,
        playfield: PlayfieldSettings,
        board: Board | None = None,
        board_collision_processing: BoardCollisionProcessing | None = None,
    ) -> None:
        self._settings = gameplay
        self._playfield = playfield
        self._board = board
        self._board_collision_processing = board_collision_processing or BoardCollisionProcessing()
        self._last_board_collisions: tuple[BoardCollisionResult, ...] = ()
        self._last_paddle_hits = 0
        self._paddle: _Paddle
        self._balls: list[_Ball]
        self.reset()

    # {
    #   Responsibility: [last_board_collisions: Return block-collision results from the most recent update.]
    #   Action: [1: expose the stored collision tuple without changing it.]
    #   Param: [self: PaddleBallProcessing instance holding current movement and collision state.]
    #   Return: [tuple[BoardCollisionResult, ...]]
    # }
    @property
    def last_board_collisions(self) -> tuple[BoardCollisionResult, ...]:
        return self._last_board_collisions

    # {
    #   Responsibility: [last_paddle_hits: Return the paddle-hit count from the most recent update.]
    #   Action: [1: expose the stored hit count without changing it.]
    #   Param: [self: PaddleBallProcessing instance holding current movement and collision state.]
    #   Return: [int]
    # }
    @property
    def last_paddle_hits(self) -> int:
        return self._last_paddle_hits

    # {
    #   Responsibility: [set_board: Replace the active board without coupling board creation to this processor]
    #   Action: [1: Replace the active board without coupling board creation to this processor]
    #   Param: [self: PaddleBallProcessing instance holding current movement and collision state. board: Replacement collision board, or None to disable block collisions.]
    #   Return: [None]
    # }
    def set_board(self, board: Board | None) -> None:
        """Replace the active board without coupling board creation to this processor."""

        self._board = board
        self._last_board_collisions = ()

    # {
    #   Responsibility: [reset: Restore the paddle and single ball to their starting positions]
    #   Action: [1: center the paddle above the playfield bottom margin; 2: normalize the initial ball direction to configured speed; 3: place the ball above the paddle; 4: clear per-frame collision counts]
    #   Param: [self: Processor whose gameplay state is reset.]
    #   Return: [None]
    # }
    def reset(self) -> None:
        paddle_width = float(self._settings.paddle_size.width)
        paddle_height = float(self._settings.paddle_size.height)
        paddle_x = (self._playfield.width - paddle_width) / 2.0
        paddle_y = self._playfield.height - self._settings.paddle_bottom_margin - paddle_height
        self._paddle = _Paddle(paddle_x, paddle_y, paddle_width, paddle_height)

        direction = self._settings.ball_initial_direction
        length = hypot(direction.x, direction.y)
        vx = direction.x / length * self._settings.ball_speed
        vy = direction.y / length * self._settings.ball_speed
        size = float(self._settings.ball_size)
        self._balls = [
            _Ball(
                x=(self._playfield.width - size) / 2.0,
                y=paddle_y - size - float(self._settings.ball_paddle_gap),
                vx=vx,
                vy=vy,
                size=size,
            )
        ]
        self._last_board_collisions = ()
        self._last_paddle_hits = 0

    # {
    #   Responsibility: [update: Advance gameplay and return True when all balls have fallen out]
    #   Action: [1: Advance gameplay and return True when all balls have fallen out]
    #   Param: [self: PaddleBallProcessing instance holding current movement and collision state. delta_seconds: Elapsed frame time in seconds. move_axis: Normalized horizontal paddle movement, clamped to -1 through 1.]
    #   Return: [bool]
    # }
    def update(self, delta_seconds: float, move_axis: float) -> bool:
        """Advance gameplay and return True when all balls have fallen out."""
        axis = max(-1.0, min(1.0, move_axis))
        steps = self._substep_count(delta_seconds)
        step_dt = delta_seconds / steps

        collisions: list[BoardCollisionResult] = []
        paddle_hits = 0
        for _ in range(steps):
            self._paddle.x += axis * self._settings.paddle_speed * step_dt
            self._paddle.x = max(
                0.0,
                min(self._paddle.x, self._playfield.width - self._paddle.width),
            )

            survivors: list[_Ball] = []
            for ball in self._balls:
                previous_x = ball.x
                previous_y = ball.y
                ball.x += ball.vx * step_dt
                ball.y += ball.vy * step_dt

                if ball.x < 0.0:
                    ball.x = 0.0
                    ball.vx = abs(ball.vx)
                elif ball.x + ball.size > self._playfield.width:
                    ball.x = self._playfield.width - ball.size
                    ball.vx = -abs(ball.vx)

                if ball.y < 0.0:
                    ball.y = 0.0
                    ball.vy = abs(ball.vy)

                if self._board is not None:
                    collision = self._board_collision_processing.resolve(
                        ball,
                        self._board,
                        previous_x=previous_x,
                        previous_y=previous_y,
                    )
                    if collision.collided:
                        collisions.append(collision)
                        self._accelerate_ball(ball)

                if self._intersects_paddle(ball) and ball.vy > 0:
                    ball.y = self._paddle.y - ball.size
                    self._deflect_from_paddle(ball)
                    paddle_hits += 1

                if ball.y <= self._playfield.height:
                    survivors.append(ball)

            self._balls = survivors
            if not self._balls:
                break

        self._last_board_collisions = tuple(collisions)
        self._last_paddle_hits = paddle_hits
        return not self._balls

    # {
    #   "責務": {
    #     "_substep_count": "高速移動や長いフレーム時間ですり抜けが起きないよう、1フレームの分割数を求める。"
    #   },
    #   "処理": [
    #     "ボールが無いか時間が0以下なら1を返す。",
    #     "ボールの最大移動距離を最小ボール半径（下限1.0）で割り、切り上げた値を返す。",
    #     "負荷暴走を防ぐため最大64分割までに抑える。"
    #   ],
    #   "引数": {
    #     "delta_seconds": "経過時間（秒）。"
    #   },
    #   "戻り値": ["int"]
    # }
    def _substep_count(self, delta_seconds: float) -> int:
        if delta_seconds <= 0.0 or not self._balls:
            return 1
        max_distance = max(hypot(ball.vx, ball.vy) * delta_seconds for ball in self._balls)
        max_step = max(min(ball.size for ball in self._balls) * 0.5, 1.0)
        return min(64, max(1, ceil(max_distance / max_step)))

    # {
    #   "責務": {
    #     "_accelerate_ball": "ブロック衝突時に設定された増分だけボールの速さを上げ、上限が指定されていれば超えないようにする。"
    #   },
    #   "処理": [
    #     "増分が0以下または現在の速さが0以下なら何もしない。",
    #     "上限が設定済みで既に上限以上なら何もしない。",
    #     "向きを保ったまま速さを増分だけ加算し、上限があれば抑える。"
    #   ],
    #   "引数": {
    #     "ball": "ブロックに衝突したボール。"
    #   },
    #   "戻り値": ["None"]
    # }
    def _accelerate_ball(self, ball: _Ball) -> None:
        increment = self._settings.ball_speed_increment
        if increment <= 0.0:
            return
        speed = hypot(ball.vx, ball.vy)
        if speed <= 0.0:
            return
        new_speed = speed + increment
        max_speed = self._settings.ball_max_speed
        if max_speed is not None:
            if speed >= max_speed:
                return
            new_speed = min(new_speed, max_speed)
        scale = new_speed / speed
        ball.vx *= scale
        ball.vy *= scale

    # {
    #   "責務": {
    #     "_deflect_from_paddle": "パドルのどこに当たったかで反射角を変え、速さを保ったままボールを上向きに返す。最大角度は設定で変えられ、0なら角度を変えない単純反射になる。"
    #   },
    #   "処理": [
    #     "パドル中心からボール中心までのずれを-1から1へ正規化する。",
    #     "最大角度が0なら縦成分だけを上向きにして終了する。",
    #     "ずれに応じた角度で、元の速さを保って速度を設定する。"
    #   ],
    #   "引数": {
    #     "ball": "パドルに当たったボール。"
    #   },
    #   "戻り値": ["None"]
    # }
    def _deflect_from_paddle(self, ball: _Ball) -> None:
        max_angle = self._settings.paddle_max_bounce_angle
        if max_angle <= 0.0:
            ball.vy = -abs(ball.vy)
            return
        speed = hypot(ball.vx, ball.vy)
        center = self._paddle.x + self._paddle.width / 2.0
        offset = (ball.x + ball.size / 2.0 - center) / (self._paddle.width / 2.0)
        offset = max(-1.0, min(1.0, offset))
        angle = radians(max_angle) * offset
        ball.vx = speed * sin(angle)
        ball.vy = -speed * cos(angle)

    # {
    #   Responsibility: [_intersects_paddle: Test whether the ball rectangle overlaps the paddle rectangle]
    #   Action: [1: compare the ball and paddle edges on both axes; 2: return true only when the rectangles overlap]
    #   Param: [self: Processor providing the paddle bounds. ball: Ball position and size to test.]
    #   Return: [bool]
    # }
    def _intersects_paddle(self, ball: _Ball) -> bool:
        return (
            ball.x < self._paddle.x + self._paddle.width
            and ball.x + ball.size > self._paddle.x
            and ball.y < self._paddle.y + self._paddle.height
            and ball.y + ball.size > self._paddle.y
        )

    # {
    #   Responsibility: [snapshot: Return immutable gameplay geometry for UI rendering]
    #   Action: [1: copy paddle bounds, active ball positions, and playfield dimensions into a GameplaySnapshot]
    #   Param: [self: Processor whose current gameplay state is captured.]
    #   Return: [GameplaySnapshot]
    # }
    def snapshot(self) -> GameplaySnapshot:
        return GameplaySnapshot(
            paddle=RectSnapshot(
                x=self._paddle.x,
                y=self._paddle.y,
                width=self._paddle.width,
                height=self._paddle.height,
            ),
            balls=tuple(BallSnapshot(x=b.x, y=b.y, size=b.size) for b in self._balls),
            playfield_width=float(self._playfield.width),
            playfield_height=float(self._playfield.height),
        )
