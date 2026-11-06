from breakout_forge.app import create_application
from breakout_forge.contracts.frame import FrameRequest
from breakout_forge.process.processing.frame_processing import FrameProcessing
from breakout_forge.ui.commander import UiCommander


# {
#   "責務": {
#     "test_frame_processing_accepts_non_negative_delta": "フレーム処理が正の時間差分を持つ要求を受け付けることを確認する。"
#   },
#   "処理": [
#     "delta_secondsを1/60にしてフレーム処理を実行する。",
#     "処理結果でアプリケーションが実行中のままであることを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_frame_processing_accepts_non_negative_delta() -> None:
    result = FrameProcessing().execute(FrameRequest(delta_seconds=1 / 60))
    assert result.running is True


# {
#   "責務": {
#     "test_frame_processing_rejects_negative_delta": "フレーム処理が負の時間差分を持つ要求を拒否することを確認する。"
#   },
#   "処理": [
#     "delta_secondsを-0.1にしてフレーム処理を実行する。",
#     "ValueErrorに0以上である必要があることが示されるのを確認する。",
#     "負の時間差分が受け付けられた場合はテストを失敗させる。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_frame_processing_rejects_negative_delta() -> None:
    try:
        FrameProcessing().execute(FrameRequest(delta_seconds=-0.1))
    except ValueError as exc:
        assert "non-negative" in str(exc)
    else:
        raise AssertionError("negative delta_seconds must be rejected")


# {
#   "責務": {
#     "test_application_composition_returns_ui_commander": "アプリケーション生成処理がUiCommanderを返すことを確認する。"
#   },
#   "処理": [
#     "既定の設定でアプリケーションを生成する。",
#     "返されたオブジェクトがUiCommanderであることを確認する。"
#   ],
#   "引数": {},
#   "戻り値": []
# }
def test_application_composition_returns_ui_commander() -> None:
    app = create_application()
    assert isinstance(app, UiCommander)
