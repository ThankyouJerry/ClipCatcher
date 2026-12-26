import io
from unittest.mock import MagicMock, patch

import pytest

from core.download_job import DownloadJob


@pytest.mark.parametrize("empty", [False, True])
def test_zero_exit_without_nonempty_final_file_is_failure(tmp_path, empty):
    result = tmp_path / "output.mp4"
    if empty:
        result.touch()
    job = DownloadJob("https://example.com/video", str(result.with_suffix("")))
    completed, errors = [], []
    job.download_completed.connect(completed.append)
    job.download_error.connect(errors.append)
    proc = MagicMock()
    proc.stdout = io.StringIO(f"[download] 100%\nCLIPCATCHER_OUTPUT:{result}\n")
    proc.returncode = 0
    proc.poll.return_value = 0
    with patch("core.download_job.resolve_yt_dlp_binary", return_value="/bin/yt-dlp"), \
         patch("core.download_job.get_ffmpeg_binary", return_value="/bin/ffmpeg"), \
         patch("core.download_job.subprocess.Popen", return_value=proc):
        job.run()
    assert not completed
    assert errors and "비어 있습니다" in errors[0]


def test_100_percent_is_reserved_for_final_saved_result(tmp_path):
    job = DownloadJob("https://example.com/video", str(tmp_path / "output"))
    result = tmp_path / "final.mp4"
    result.write_bytes(b"media")
    progress, completed = [], []
    job.progress_updated.connect(lambda pct, *_: progress.append(pct))
    job.download_completed.connect(lambda path: completed.append(path))
    job._progress_hook({"status": "downloading", "downloaded_bytes": 10, "total_bytes": 10})
    job._progress_hook({"status": "finished"})
    assert progress == [99, 99]
    assert not completed
    job._complete_download(result)
    assert completed == [str(result)]


def test_failure_logs_do_not_expose_url_and_access_token(tmp_path, capsys):
    job = DownloadJob("https://example.com/video", str(tmp_path / "output"))
    proc = MagicMock()
    proc.stdout = io.StringIO("HTTP 503 https://example.invalid/signed?token=PRIVATE\nAuthorization: Bearer PRIVATE\n")
    proc.returncode = 1
    with patch("core.download_job.resolve_yt_dlp_binary", return_value="/bin/yt-dlp"), \
         patch("core.download_job.get_ffmpeg_binary", return_value="/bin/ffmpeg"), \
         patch("core.download_job.subprocess.Popen", return_value=proc):
        with pytest.raises(Exception) as failure:
            job._run_ytdlp_binary_download()
    assert "HTTP 503" in str(failure.value)
    assert "PRIVATE" not in str(failure.value)
    assert "PRIVATE" not in capsys.readouterr().out
