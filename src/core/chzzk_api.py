"""CHZZK API client used by ClipCatcher."""
from __future__ import annotations

import asyncio
import json
import math
from typing import Dict, List, Optional
from urllib.parse import urlsplit

import aiohttp

from core.url_utils import parse_media_url
from core.network_proxy import https_proxy_for


class ChzzkAPI:
    """Fetch public CHZZK VOD and clip metadata."""

    BASE_URL = "https://api.chzzk.naver.com"
    API_RESPONSE_LIMIT = 5 * 1024 * 1024
    RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}

    def __init__(self, request_timeout: Optional[aiohttp.ClientTimeout] = None):
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36"
            ),
            "Accept": "application/json",
        }
        self.request_timeout = request_timeout or aiohttp.ClientTimeout(
            total=20,
            connect=5,
            sock_read=15,
        )

    @staticmethod
    def parse_url(url: str) -> Optional[Dict[str, str]]:
        """Return the supported media type and identifier for the main UI."""
        return parse_media_url(url)

    async def _request_json(self, url: str, headers: Dict[str, str]) -> Dict:
        """Fetch a bounded JSON response with retries for transient failures."""
        last_failure = "알 수 없는 네트워크 오류"
        for attempt in range(3):
            try:
                async with aiohttp.ClientSession(timeout=self.request_timeout) as session:
                    async with session.get(
                        url,
                        headers=headers,
                        allow_redirects=False,
                        proxy=https_proxy_for(url),
                    ) as response:
                        if response.status == 200:
                            payload = bytearray()
                            async for chunk in response.content.iter_chunked(64 * 1024):
                                payload.extend(chunk)
                                if len(payload) > self.API_RESPONSE_LIMIT:
                                    raise RuntimeError(
                                        "CHZZK API 응답이 허용 크기를 초과했습니다."
                                    )
                            try:
                                data = json.loads(
                                    bytes(payload).decode(response.charset or "utf-8")
                                )
                            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                                raise RuntimeError(
                                    "CHZZK API 응답 형식이 올바르지 않습니다."
                                ) from exc
                            if not isinstance(data, dict):
                                raise RuntimeError(
                                    "CHZZK API 응답 형식이 올바르지 않습니다."
                                )
                            return data

                        if response.status in {401, 403}:
                            raise RuntimeError(
                                f"CHZZK 콘텐츠에 접근할 수 없습니다. (HTTP {response.status}) "
                                "로그인 쿠키 또는 시청 권한을 확인해주세요."
                            )
                        if response.status == 404:
                            raise RuntimeError("CHZZK 콘텐츠를 찾을 수 없습니다. (HTTP 404)")
                        if response.status not in self.RETRYABLE_STATUS_CODES:
                            raise RuntimeError(
                                f"CHZZK API 요청 실패 (HTTP {response.status})"
                            )
                        if response.status == 429:
                            last_failure = "요청이 너무 많습니다. (HTTP 429) 잠시 후 다시 시도해주세요."
                        else:
                            last_failure = f"서버 응답 오류입니다. (HTTP {response.status}) 잠시 후 다시 시도해주세요."
            except asyncio.TimeoutError:
                last_failure = "응답 시간이 초과되었습니다."
            except aiohttp.ClientHttpProxyError as exc:
                last_failure = f"프록시 연결이 거부되었습니다. (HTTP {exc.status}) 프록시 설정 또는 관리자 정책을 확인해주세요."
            except aiohttp.ClientConnectorCertificateError:
                last_failure = "TLS 인증서를 확인할 수 없습니다. 시스템 날짜와 신뢰 인증서를 확인해주세요."
            except aiohttp.ClientSSLError:
                last_failure = "TLS 보안 연결에 실패했습니다. 네트워크와 인증서 설정을 확인해주세요."
            except aiohttp.ClientProxyConnectionError:
                last_failure = "설정된 프록시에 연결할 수 없습니다. 프록시 상태를 확인해주세요."
            except aiohttp.ClientError as exc:
                # Never expose exception text: it can contain cookies, proxy
                # credentials, signed playback URLs or response bodies.
                last_failure = f"네트워크 요청에 실패했습니다. ({type(exc).__name__}) 연결 상태를 확인해주세요."

            if attempt < 2:
                await asyncio.sleep(0.4 * (2**attempt))

        raise RuntimeError(f"CHZZK API {last_failure}") from None

    def _request_headers(self, cookies: str) -> Dict[str, str]:
        headers = self.headers.copy()
        if cookies:
            headers["Cookie"] = cookies
        return headers

    @staticmethod
    def _fallback_resolution(page_url: str) -> Dict:
        return {
            "quality": "best",
            "label": "자동 선택 (다운로드 시 화질 결정)",
            "url": page_url,
            "height": 0,
            "width": 0,
        }

    @staticmethod
    def _reported_bitrate(value: object) -> Dict[str, int]:
        """Only expose a positive, finite source-reported bitrate in bits/s."""
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            if math.isfinite(value) and value >= 1:
                return {"bitrate": int(value)}
        return {}

    async def fetch_vod_metadata(self, video_id: str, cookies: str = "") -> Dict:
        """Fetch metadata for a CHZZK VOD."""
        headers = self._request_headers(cookies)
        url = f"{self.BASE_URL}/service/v3/videos/{video_id}"
        page_url = f"https://chzzk.naver.com/video/{video_id}"
        data = await self._request_json(url, headers)

        video = data.get("content")
        if not isinstance(video, dict):
            raise RuntimeError("CHZZK 영상을 찾을 수 없습니다.")

        vod_status = video.get("vodStatus", "UNKNOWN")
        in_key = video.get("inKey", "")
        playback_video_id = video.get("videoId", "")
        resolutions = self._parse_resolutions(video)

        if (
            not resolutions
            and vod_status == "ABR_HLS"
            and in_key
            and playback_video_id
        ):
            resolutions = await self._fetch_abr_resolutions(
                playback_video_id,
                in_key,
                page_url,
                headers,
            )
        if not resolutions and vod_status == "ABR_HLS":
            resolutions = [self._fallback_resolution(page_url)]

        channel = video.get("channel") or {}
        return {
            "id": video.get("videoNo"),
            "type": "vod",
            "title": video.get("videoTitle", "Untitled"),
            "thumbnail": video.get("thumbnailImageUrl", ""),
            "duration": video.get("duration", 0),
            # Fast-replay metadata can still change while HLS is finalized.
            "duration_is_reliable": vod_status == "ABR_HLS",
            "channel_name": channel.get("channelName", "Unknown"),
            "publish_date": video.get("publishDate", ""),
            "resolutions": resolutions,
            "vod_status": vod_status,
            "is_downloadable": vod_status == "ABR_HLS",
            "liveRewindPlaybackJson": video.get("liveRewindPlaybackJson"),
            "adult": video.get("adult"),
            "paid_product_id": video.get("paidProductId"),
            "blind_type": video.get("blindType"),
            "url": page_url,
        }

    async def fetch_clip_metadata(self, clip_id: str, cookies: str = "") -> Dict:
        """Fetch and merge the current CHZZK clip detail and play-info APIs."""
        headers = self._request_headers(cookies)
        page_url = f"https://chzzk.naver.com/clips/{clip_id}"
        detail_url = (
            f"{self.BASE_URL}/service/v1/clips/{clip_id}/detail"
            "?optionalProperties=OWNER_CHANNEL"
        )
        play_url = f"{self.BASE_URL}/service/v1/play-info/clip/{clip_id}"
        detail_data, play_data = await asyncio.gather(
            self._request_json(detail_url, headers),
            self._request_json(play_url, headers),
        )

        clip = detail_data.get("content")
        play_info = play_data.get("content")
        if not isinstance(clip, dict) or not isinstance(play_info, dict):
            raise RuntimeError("CHZZK 클립을 찾을 수 없습니다.")

        playback_video_id = play_info.get("videoId") or clip.get("videoId") or ""
        in_key = play_info.get("inKey", "")
        resolutions: List[Dict] = []
        if playback_video_id and in_key:
            resolutions = await self._fetch_abr_resolutions(
                playback_video_id,
                in_key,
                page_url,
                headers,
                prefer_direct=True,
            )
        if not resolutions:
            resolutions = [self._fallback_resolution(page_url)]

        optional = clip.get("optionalProperty") or {}
        owner = optional.get("ownerChannel") or play_info.get("ownerChannel") or {}
        return {
            "id": clip.get("clipUID") or clip_id,
            "type": "clip",
            "title": clip.get("clipTitle") or play_info.get("contentTitle") or "Untitled",
            "thumbnail": clip.get("thumbnailImageUrl", ""),
            "duration": clip.get("duration", 0),
            "duration_is_reliable": True,
            "channel_name": owner.get("channelName", "Unknown"),
            "publish_date": clip.get("createdDate", ""),
            "resolutions": resolutions,
            "vod_status": play_info.get("vodStatus", "UNKNOWN"),
            "is_downloadable": bool(resolutions),
            "url": page_url,
        }

    async def _fetch_abr_resolutions(
        self,
        video_id: str,
        in_key: str,
        page_url: str,
        headers: Dict[str, str],
        prefer_direct: bool = False,
    ) -> List[Dict]:
        """Fetch ABR_HLS quality information from NAVER's playback API."""
        media_url = (
            f"https://apis.naver.com/neonplayer/vodplay/v2/playback/{video_id}"
            f"?key={in_key}&cc=KR&tz=Asia%2FSeoul&lc=ko_KR&cpl=ko_KR"
            "&service=chzzk&mediaProtocol=hls&application=PC_WEB"
        )
        playback_headers = headers.copy()
        playback_headers.update(
            {
                "Referer": page_url,
                "Origin": "https://chzzk.naver.com",
            }
        )

        try:
            playback = await self._request_json(media_url, playback_headers)
        except RuntimeError as exc:
            print(f"[ABR] 화질 목록 가져오기 실패: {exc}")
            return []

        resolutions: List[Dict] = []
        seen_heights = set()
        for period in playback.get("period", []):
            if not isinstance(period, dict):
                continue
            for adaptation in period.get("adaptationSet", []):
                if not isinstance(adaptation, dict):
                    continue
                if not adaptation.get("mimeType", "").startswith("video"):
                    continue
                if prefer_direct and adaptation.get("mimeType") != "video/mp4":
                    continue
                for representation in adaptation.get("representation", []):
                    if not isinstance(representation, dict):
                        continue
                    height = representation.get("height")
                    if not height or height in seen_heights:
                        continue
                    seen_heights.add(height)
                    quality_id = ""
                    for item in representation.get("any", []):
                        if isinstance(item, dict) and item.get("kind") == "qualityId":
                            quality_id = item.get("value", "")
                            break
                    stream_url = page_url
                    if prefer_direct and adaptation.get("mimeType") == "video/mp4":
                        stream_url = self._progressive_stream_url(representation) or page_url
                    resolutions.append(
                        {
                            "quality": quality_id or f"{height}p",
                            "label": f"{height}p",
                            "url": stream_url,
                            "height": height,
                            "width": representation.get("width", 0),
                            **self._reported_bitrate(representation.get("bandwidth")),
                        }
                    )

        resolutions.sort(key=lambda item: item["height"], reverse=True)
        return resolutions

    @staticmethod
    def _progressive_stream_url(representation: Dict) -> Optional[str]:
        """Return a trusted signed progressive URL from playback metadata."""
        for item in representation.get("baseURL", []):
            candidate = item.get("value") if isinstance(item, dict) else item
            if not isinstance(candidate, str):
                continue
            try:
                parts = urlsplit(candidate)
                port = parts.port
            except ValueError:
                continue
            host = (parts.hostname or "").lower()
            trusted_host = (
                host == "pstatic.net"
                or host.endswith(".pstatic.net")
                or host == "naver.com"
                or host.endswith(".naver.com")
            )
            if (
                parts.scheme == "https"
                and trusted_host
                and not parts.username
                and not parts.password
                and port in {None, 443}
            ):
                return candidate
        return None

    def _parse_resolutions(self, video: Dict) -> List[Dict]:
        """Parse fast-replay tracks from liveRewindPlaybackJson."""
        playback_json = video.get("liveRewindPlaybackJson")
        if not playback_json:
            return []

        try:
            playback_data = json.loads(playback_json)
        except (TypeError, json.JSONDecodeError):
            return []
        if not isinstance(playback_data, dict):
            return []

        media_list = playback_data.get("media") or []
        if not media_list or not isinstance(media_list[0], dict):
            return []
        media = media_list[0]
        master_url = media.get("path", "")
        if not master_url:
            return []

        resolutions = []
        for track in media.get("encodingTrack", []):
            if not isinstance(track, dict):
                continue
            resolutions.append(
                {
                    "quality": track.get("encodingTrackId", ""),
                    "label": f"{track.get('videoHeight', 0)}p",
                    "url": master_url,
                    "width": track.get("videoWidth", 0),
                    "height": track.get("videoHeight", 0),
                    **self._reported_bitrate(track.get("videoBitRate")),
                }
            )
        resolutions.sort(key=lambda item: item["height"], reverse=True)
        return resolutions

    @staticmethod
    def is_clear_fast_replay(video_data: Dict) -> bool:
        """Allow only explicitly public, unpaid, unprotected HLS replay metadata."""
        if (video_data.get("adult") is not False or "paid_product_id" not in video_data
                or video_data.get("paid_product_id") is not None or "blind_type" not in video_data
                or video_data.get("blind_type") is not None):
            return False
        try:
            playback = json.loads(video_data.get("liveRewindPlaybackJson") or "{}")
        except (TypeError, json.JSONDecodeError):
            return False
        if not isinstance(playback, dict):
            return False
        meta = playback.get("meta") or {}
        if not isinstance(meta, dict) or meta.get("paidLive") is not False or meta.get("playbackAuthType") != "NONE":
            return False
        media_list = playback.get("media")
        return (isinstance(media_list, list) and len(media_list) == 1
                and isinstance(media_list[0], dict) and media_list[0].get("protocol") == "HLS"
                and bool(media_list[0].get("path")))

    @staticmethod
    def get_master_playlist_url(video_data: Dict) -> Optional[str]:
        """Return the signed master playlist URL from fast-replay metadata."""
        playback_json = video_data.get("liveRewindPlaybackJson")
        if not playback_json:
            return None
        try:
            playback_data = json.loads(playback_json)
        except (TypeError, json.JSONDecodeError):
            return None
        if not isinstance(playback_data, dict):
            return None

        for media in playback_data.get("media", []):
            if isinstance(media, dict) and media.get("path"):
                return media["path"]
        return None
