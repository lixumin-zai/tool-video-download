import os
import json
import logging
from setup_logging import setup_logging
setup_logging(log_level="INFO")
logger = logging.getLogger(__name__)

from src.video_downloader import VideoDownloader

def main():
    video_downloader = VideoDownloader("")
    # space_video_info_list = video_downloader.get_space_video_info(
    #     space_id="33948238",
    #     page=1,
    #     page_end=5
    # )

    # # 自定义
    # os.path.exists("output") or os.makedirs("output", exist_ok=True)
    # with open("output/space_video_info.json", "w", encoding="utf-8") as f:
    #     new_space_video_info_list = []
    #     for space_video_info in space_video_info_list:
    #         if "智慧的大聪明" in space_video_info["title"]:
    #             new_space_video_info_list.append(space_video_info)     
    #     json.dump(new_space_video_info_list, f, ensure_ascii=False, indent=4)

    

if __name__ == "__main__":
    main()