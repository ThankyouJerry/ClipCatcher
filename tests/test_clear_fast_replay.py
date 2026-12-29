import asyncio
import json
import shutil
import subprocess
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

import cli
from core.chzzk_api import ChzzkAPI
from core.error_diagnostics import annotate_hls_compat_error
from core.segment_downloader import SegmentDownloader


def metadata():
    remote = 'https://vod.navercdn.com/fixture/'
    return {
        'type': 'vod', 'id': '1', 'title': 'synthetic', 'vod_status': 'UPLOAD',
        'adult': False, 'paid_product_id': None, 'blind_type': None,
        'resolutions': [{'label': '1080p', 'height': 1080}],
        'liveRewindPlaybackJson': json.dumps({'meta': {'paidLive': False, 'playbackAuthType': 'NONE'},
                                             'media': [{'protocol':'HLS', 'path': remote+'master.m3u8'}]})
    }

@pytest.mark.parametrize('changed', [None, {'adult':True}, {'adult':None}, {'paid_product_id':123}, {'blind_type':'restricted'}, {'liveRewindPlaybackJson':'{}'}])
def test_metadata_fails_closed(changed):
    data=metadata()
    if changed: data.update(changed)
    assert ChzzkAPI.is_clear_fast_replay(data) == (changed is None)

@pytest.mark.parametrize('key', ['#EXT-X-KEY:METHOD=AES-128,URI="key"', '#EXT-X-KEY:METHOD=SAMPLE-AES', '#EXT-X-SESSION-KEY:METHOD=SAMPLE-AES', '#EXT-X-DISCONTINUITY', '#EXT-X-BYTERANGE:1000'])
def test_rejects_protection_or_unsupported_playlist(key):
    with pytest.raises(RuntimeError):
        SegmentDownloader._validate_clear_playlist('#EXTM3U\n'+key+'\n')

@pytest.mark.parametrize('uri', ['http://naver.com/media', 'https://navercdn.com.evil.invalid/media', 'https://user:password@navercdn.com/media', 'https://navercdn.com:9000/x', 'https://127.0.0.1/x'])
def test_rejects_nontrusted_https_media(uri):
    with pytest.raises(RuntimeError): SegmentDownloader._validate_https_url(uri)

def test_rejects_non_mp4_and_encrypted_markers(tmp_path):
    path=tmp_path/'fixture.m4v'
    path.write_bytes(b'<?php fake')
    with pytest.raises(RuntimeError): SegmentDownloader._validate_mp4_fragment(path, False)
    path.write_bytes(b'\x00\x00\x00\x0cmoof' + b'senc' + b'\x00\x00\x00\x08mdat')
    with pytest.raises(RuntimeError,match='보호'): SegmentDownloader._validate_mp4_fragment(path, False)


def test_diagnostic_is_specific_and_removes_signed_url():
    msg=annotate_hls_compat_error('detected format mov,mp4 extension mismatches allowed extensions in url https://navercdn.com/secret.m4v?token=PRIVATE')
    assert '일반 다시보기' in msg and 'PRIVATE' not in msg
    assert '일반 다시보기' not in annotate_hls_compat_error('HTTP 403')


def test_existing_cli_fast_replay_route_with_synthetic_mp4_and_unchanged_ffmpeg(tmp_path, capsys):
    ffmpeg=shutil.which('ffmpeg'); ffprobe=shutil.which('ffprobe')
    if not ffmpeg or not ffprobe: pytest.skip('requires local ffmpeg and ffprobe')
    source=tmp_path/'source'; source.mkdir()
    subprocess.run([ffmpeg,'-hide_banner','-loglevel','error','-f','lavfi','-i','color=c=blue:s=160x90:r=25','-f','lavfi','-i','sine=frequency=220:sample_rate=48000','-t','4','-c:v','libx264','-g','25','-c:a','aac','-f','hls','-hls_segment_type','fmp4','-hls_time','1','-hls_playlist_type','vod','-hls_fmp4_init_filename','init.mp4','-hls_segment_filename','seg%02d.m4v','variant.m3u8'],check=True,cwd=source)
    fetched=[]
    async def text(downloader, url):
        downloader._validate_https_url(url)
        if url.endswith('master.m3u8'):
            return '#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=1000,RESOLUTION=1920x1080\nvariant.m3u8\n'
        return (source/'variant.m3u8').read_text()
    async def fetch(downloader, url, output_path, **kwargs):
        downloader._validate_https_url(url)
        name=url.rsplit('/',1)[-1]
        fetched.append(name)
        shutil.copyfile(source/name,output_path)
    out=tmp_path/'output'
    args=cli.build_parser().parse_args(['download','https://chzzk.naver.com/video/1','--start','1.2','--end','2.8','-o',str(out)])
    with patch.object(ChzzkAPI,'fetch_vod_metadata',new=AsyncMock(return_value=metadata())), patch.object(SegmentDownloader,'_fetch_text',text), patch.object(SegmentDownloader,'_download_file',fetch), patch('core.ffmpeg_utils.get_ffmpeg_binary',return_value=ffmpeg):
        assert cli.run_download(args,metadata())==0
    report=json.loads(subprocess.check_output([ffprobe,'-v','error','-show_format','-show_streams','-of','json',str(next(out.glob('*.mp4')))]))
    assert abs(float(report['format']['duration']) - 1.6)<0.12
    assert {stream['codec_type'] for stream in report['streams']}=={'audio','video'}
    assert fetched==['init.mp4','seg01.m4v','seg02.m4v']

@pytest.mark.parametrize('status', [301,302,307,308,401,403])
def test_playlist_and_segment_no_redirect_or_auth_retry(tmp_path,status):
    from unittest.mock import MagicMock
    class Response:
        async def __aenter__(self): return self
        async def __aexit__(self,*args): return False
    response=Response(); response.status=status
    response.headers={'Location':'https://untrusted.invalid/fixture.m4s'}
    downloader=SegmentDownloader(); downloader.session=MagicMock()
    downloader.session.get.return_value=response
    url='https://vod.navercdn.com/fixture.m4s'
    with pytest.raises(RuntimeError): asyncio.run(downloader._fetch_text(url))
    with pytest.raises(RuntimeError): asyncio.run(downloader._download_file(url,str(tmp_path/'segment')))
    assert downloader.session.get.call_count==2
    assert all(call.kwargs['allow_redirects'] is False for call in downloader.session.get.call_args_list)
    assert not (tmp_path/'segment').exists()


def test_regular_vod_transition_uses_existing_ytdlp_route(tmp_path):
    from core.download_job import DownloadJob
    job=DownloadJob('https://chzzk.naver.com/video/1',str(tmp_path/'out'),use_manual_download=True,video_id='1')
    data={'vod_status':'ABR_HLS','url':'https://chzzk.naver.com/video/1'}
    with patch.object(ChzzkAPI,'fetch_vod_metadata',new=AsyncMock(return_value=data)), patch.object(job,'_run_ytdlp_download') as ytdlp, patch.object(ChzzkAPI,'is_clear_fast_replay') as clear:
        job._run_manual_download()
    ytdlp.assert_called_once_with(); clear.assert_not_called()
