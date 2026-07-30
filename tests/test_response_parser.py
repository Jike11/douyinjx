from src.services.douyin_service import parse_aweme_detail


def test_parse_aweme_detail_chooses_best_bitrate() -> None:
    aweme = {
        "aweme_id": "7489165037569471754",
        "desc": "demo",
        "author": {"nickname": "tester"},
        "video": {
            "duration": 12345,
            "bit_rate": [
                {
                    "FPS": 24,
                    "bit_rate": 1000,
                    "play_addr": {
                        "data_size": 100,
                        "height": 720,
                        "width": 1280,
                        "url_list": ["http://example.com/720.mp4"],
                    },
                },
                {
                    "FPS": 30,
                    "bit_rate": 2000,
                    "play_addr": {
                        "data_size": 200,
                        "height": 1080,
                        "width": 1920,
                        "url_list": ["http://example.com/1080.mp4"],
                    },
                },
            ],
        },
    }

    parsed = parse_aweme_detail(aweme)
    assert parsed["video_url"] == "http://example.com/1080.mp4"
    assert parsed["width"] == 1920
    assert parsed["height"] == 1080
