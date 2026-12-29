from breakout_forge.contracts.frame import FrameRequest
from breakout_forge.contracts.game_state import GameState
from breakout_forge.process.processing.frame_processing import FrameProcessing
from breakout_forge.process.processing.state_processing import StateProcessing


# {
#   "責務": {
#     "test_state_starts_ready_and_enters_playing": "初期状態とゲーム開始時の状態遷移を確認する。"
#   },
#   "処理": [
#     "状態処理を作成する。",
#     "初期状態がREADYであることを検証する。",
#     "開始を要求し、状態がPLAYINGになることを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_state_starts_ready_and_enters_playing() -> None:
    state = StateProcessing()

    assert state.state is GameState.READY
    assert state.apply_requests(start_requested=True, restart_requested=False) is GameState.PLAYING


# {
#   "責務": {
#     "test_clear_and_restart_flow": "クリアしたゲームをREADY状態から再開できることを確認する。"
#   },
#   "処理": [
#     "ゲームを開始する。",
#     "ゲームをクリア状態にし、状態がCLEARであることを検証する。",
#     "再開を要求し、状態がREADYに戻ることを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_clear_and_restart_flow() -> None:
    state = StateProcessing()
    state.apply_requests(start_requested=True, restart_requested=False)

    assert state.mark_clear() is GameState.CLEAR
    assert state.apply_requests(start_requested=False, restart_requested=True) is GameState.READY


# {
#   "責務": {
#     "test_game_over_and_restart_flow": "ゲームオーバー状態からREADY状態へ再開できることを確認する。"
#   },
#   "処理": [
#     "ゲームを開始する。",
#     "ゲームオーバーにし、状態がGAME_OVERであることを検証する。",
#     "再開を要求し、状態がREADYに戻ることを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_game_over_and_restart_flow() -> None:
    state = StateProcessing()
    state.apply_requests(start_requested=True, restart_requested=False)

    assert state.mark_game_over() is GameState.GAME_OVER
    assert state.apply_requests(start_requested=False, restart_requested=True) is GameState.READY


# {
#   "責務": {
#     "test_frame_processing_reports_current_state": "フレーム処理の結果から状態遷移を確認できることを検証する。"
#   },
#   "処理": [
#     "開始要求なしでフレームを処理する。",
#     "開始要求ありでフレームを処理する。",
#     "それぞれの戻り状態がREADYとPLAYINGであることを検証する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_frame_processing_reports_current_state() -> None:
    processing = FrameProcessing()

    ready = processing.execute(FrameRequest(delta_seconds=0.016))
    playing = processing.execute(FrameRequest(delta_seconds=0.016, start_requested=True))

    assert ready.state is GameState.READY
    assert playing.state is GameState.PLAYING


# {
#   "責務": {
#     "test_negative_delta_is_rejected": "負のフレーム時間が拒否されることを確認する。"
#   },
#   "処理": [
#     "delta_secondsに負の値を指定してフレームを実行する。",
#     "実行時にValueErrorが発生することを求める。",
#     "負の時間が受け入れられた場合はテストを失敗させる。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_negative_delta_is_rejected() -> None:
    processing = FrameProcessing()

    try:
        processing.execute(FrameRequest(delta_seconds=-0.1))
    except ValueError:
        pass
    else:
        raise AssertionError("negative delta_seconds must be rejected")
