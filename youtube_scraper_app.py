import os
import re

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


# =========================================================
# CONFIG
# =========================================================

load_dotenv()

API_KEY = os.getenv("YOUTUBE_API_KEY")

st.set_page_config(
    page_title="YouTube Comment Scraper",
    page_icon="▶️",
    layout="wide"
)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def extract_video_id(url: str) -> str | None:
    """
    Extract a YouTube video ID from common URL formats.

    Supported:
    - https://www.youtube.com/watch?v=VIDEO_ID
    - https://youtu.be/VIDEO_ID
    - https://www.youtube.com/shorts/VIDEO_ID
    - https://www.youtube.com/embed/VIDEO_ID
    """
    url = url.strip()

    patterns = [
        r"(?:youtube\.com/watch\?[^#]*v=)([A-Za-z0-9_-]{11})",
        r"(?:youtu\.be/)([A-Za-z0-9_-]{11})",
        r"(?:youtube\.com/shorts/)([A-Za-z0-9_-]{11})",
        r"(?:youtube\.com/embed/)([A-Za-z0-9_-]{11})",
    ]

    for pattern in patterns:
        match = re.search(pattern, url)

        if match:
            return match.group(1)

    return None


def get_video_info(youtube, video_id: str) -> dict | None:
    """
    Get basic metadata for a YouTube video.
    """
    response = youtube.videos().list(
        part="snippet,statistics",
        id=video_id
    ).execute()

    items = response.get("items", [])

    if not items:
        return None

    item = items[0]

    snippet = item.get("snippet", {})
    statistics = item.get("statistics", {})

    return {
        "video_id": video_id,
        "video_title": snippet.get("title", "Unknown"),
        "channel_title": snippet.get("channelTitle", "Unknown"),
        "published_at": snippet.get("publishedAt"),
        "view_count": statistics.get("viewCount", 0),
        "like_count": statistics.get("likeCount", 0),
        "comment_count": statistics.get("commentCount", 0)
    }


def scrape_comments(
    youtube,
    video_id: str,
    video_url: str,
    max_comments: int,
    comment_order: str
) -> list[dict]:
    """
    Retrieve top-level YouTube comments using pagination.

    Parameters
    ----------
    youtube : YouTube API client
    video_id : str
    video_url : str
    max_comments : int
        Maximum number of comments to collect.
    comment_order : str
        "time" or "relevance".
    """

    comments = []
    page_token = None

    while len(comments) < max_comments:

        remaining = max_comments - len(comments)
        request_size = min(100, remaining)

        request = youtube.commentThreads().list(
            part="snippet",
            videoId=video_id,
            maxResults=request_size,
            pageToken=page_token,
            textFormat="plainText",
            order=comment_order
        )

        response = request.execute()

        items = response.get("items", [])

        if not items:
            break

        for item in items:

            try:
                comment_data = (
                    item["snippet"]
                    ["topLevelComment"]
                    ["snippet"]
                )

                comment_id = (
                    item["snippet"]
                    ["topLevelComment"]
                    ["id"]
                )

                comments.append({
                    "video_id": video_id,
                    "video_url": video_url,
                    "comment_id": comment_id,
                    "published_at": comment_data.get("publishedAt"),
                    "updated_at": comment_data.get("updatedAt"),
                    "like_count": comment_data.get("likeCount", 0),
                    "text": comment_data.get("textDisplay", "")
                })

            except KeyError:
                # Skip malformed/unexpected comment objects
                continue

            if len(comments) >= max_comments:
                break

        page_token = response.get("nextPageToken")

        if not page_token:
            break

    return comments


# =========================================================
# UI
# =========================================================

st.title("YouTube Comment Scraper")

st.write(
    "Collect public top-level YouTube comments using "
    "the YouTube Data API."
)


# =========================================================
# API KEY VALIDATION
# =========================================================

if not API_KEY:
    st.error(
        "YOUTUBE_API_KEY was not found in the .env file."
    )

    st.info(
        "Create a .env file in the same directory as app.py "
        "with:\n\n"
        "YOUTUBE_API_KEY=your_api_key_here"
    )

    st.stop()


# =========================================================
# INPUTS
# =========================================================

url_input = st.text_area(
    "YouTube Video URLs",
    placeholder=(
        "Paste one YouTube URL per line\n\n"
        "https://www.youtube.com/watch?v=VIDEO_ID\n"
        "https://youtu.be/VIDEO_ID"
    ),
    height=150
)

max_comments = st.number_input(
    "Maximum comments per video",
    min_value=1,
    max_value=5000,
    value=100,
    step=100
)

comment_order = st.selectbox(
    "Comment order",
    options=["time", "relevance"],
    format_func=lambda x: (
        "Newest first" if x == "time"
        else "Most relevant first"
    )
)


# =========================================================
# SCRAPE BUTTON
# =========================================================

if st.button(
    "Scrape Comments",
    type="primary",
    use_container_width=True
):

    # -----------------------------------------------------
    # Validate URLs
    # -----------------------------------------------------

    if not url_input.strip():
        st.error(
            "Please enter at least one YouTube URL."
        )

        st.stop()

    urls = [
        url.strip()
        for url in url_input.splitlines()
        if url.strip()
    ]

    video_list = []
    seen_video_ids = set()

    for url in urls:

        video_id = extract_video_id(url)

        if not video_id:

            st.warning(
                f"Invalid YouTube URL:\n{url}"
            )

            continue

        # Prevent duplicate videos
        if video_id in seen_video_ids:
            continue

        seen_video_ids.add(video_id)

        video_list.append({
            "video_id": video_id,
            "video_url": url
        })

    if not video_list:
        st.error(
            "No valid YouTube URLs were found."
        )

        st.stop()

    # -----------------------------------------------------
    # Connect to YouTube API
    # -----------------------------------------------------

    try:

        youtube = build(
            "youtube",
            "v3",
            developerKey=API_KEY
        )

        all_comments = []

        progress = st.progress(0)

        status_text = st.empty()

        # -------------------------------------------------
        # Process videos
        # -------------------------------------------------

        for index, video in enumerate(video_list):

            video_id = video["video_id"]
            video_url = video["video_url"]

            status_text.write(
                f"Processing video {index + 1} "
                f"of {len(video_list)}..."
            )

            # ---------------------------------------------
            # Get video information
            # ---------------------------------------------

            video_info = get_video_info(
                youtube,
                video_id
            )

            if not video_info:

                st.warning(
                    f"Video not found: {video_url}"
                )

                progress.progress(
                    (index + 1) / len(video_list)
                )

                continue

            title = video_info["video_title"]

            st.write(
                f"**{title}**"
            )

            # ---------------------------------------------
            # Check whether comments exist
            # ---------------------------------------------

            if int(video_info["comment_count"]) == 0:

                st.warning(
                    "This video has no comments available."
                )

                progress.progress(
                    (index + 1) / len(video_list)
                )

                continue

            # ---------------------------------------------
            # Collect comments
            # ---------------------------------------------

            comments = scrape_comments(
                youtube=youtube,
                video_id=video_id,
                video_url=video_url,
                max_comments=int(max_comments),
                comment_order=comment_order
            )

            # ---------------------------------------------
            # Add video metadata
            # ---------------------------------------------

            for comment in comments:

                comment["video_title"] = title
                comment["channel_title"] = (
                    video_info["channel_title"]
                )
                comment["video_published_at"] = (
                    video_info["published_at"]
                )

                comment["video_view_count"] = (
                    video_info["view_count"]
                )

                comment["video_like_count"] = (
                    video_info["like_count"]
                )

                comment["video_comment_count"] = (
                    video_info["comment_count"]
                )

            all_comments.extend(comments)

            st.caption(
                f"Collected {len(comments):,} comments."
            )

            progress.progress(
                (index + 1) / len(video_list)
            )

        status_text.empty()

        # =================================================
        # DATAFRAME
        # =================================================

        if not all_comments:

            st.warning(
                "No comments were collected."
            )

            st.stop()

        df = pd.DataFrame(all_comments)

        # Reorder columns
        column_order = [
            "video_id",
            "video_title",
            "channel_title",
            "video_url",
            "video_published_at",
            "video_view_count",
            "video_like_count",
            "video_comment_count",
            "comment_id",
            "published_at",
            "updated_at",
            "like_count",
            "text"
        ]

        df = df[
            [
                column
                for column in column_order
                if column in df.columns
            ]
        ]

        # Remove empty comments
        df = df[
            df["text"]
            .fillna("")
            .str.strip()
            .ne("")
        ].copy()

        # Remove duplicate comment IDs
        df = df.drop_duplicates(
            subset="comment_id"
        ).reset_index(drop=True)

        # =================================================
        # RESULTS
        # =================================================

        st.success(
            f"Collected {len(df):,} comments "
            f"from {df['video_id'].nunique()} video(s)."
        )

        # -------------------------------------------------
        # Summary
        # -------------------------------------------------

        st.subheader("Summary")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Videos",
                df["video_id"].nunique()
            )

        with col2:
            st.metric(
                "Comments",
                len(df)
            )

        with col3:
            st.metric(
                "Avg. Comment Likes",
                round(
                    df["like_count"].mean(),
                    2
                )
            )

        with col4:
            st.metric(
                "Max Comment Likes",
                int(
                    df["like_count"].max()
                )
            )

        # -------------------------------------------------
        # Preview
        # -------------------------------------------------

        st.subheader("Dataset Preview")

        st.dataframe(
            df,
            use_container_width=True,
            height=450
        )

        # -------------------------------------------------
        # Per-video summary
        # -------------------------------------------------

        st.subheader("Comments by Video")

        video_summary = (
            df.groupby(
                ["video_id", "video_title"],
                as_index=False
            )
            .agg(
                comments=("comment_id", "count"),
                avg_likes=("like_count", "mean")
            )
        )

        video_summary["avg_likes"] = (
            video_summary["avg_likes"]
            .round(2)
        )

        st.dataframe(
            video_summary,
            use_container_width=True
        )

        # =================================================
        # DOWNLOAD CSV
        # =================================================

        csv_data = df.to_csv(
            index=False,
            encoding="utf-8-sig"
        ).encode("utf-8-sig")

        st.download_button(
            label="Download CSV",
            data=csv_data,
            file_name="youtube_comments.csv",
            mime="text/csv",
            use_container_width=True
        )

    # =====================================================
    # ERROR HANDLING
    # =====================================================

    except HttpError as e:

        st.error(
            "YouTube API error occurred."
        )

        try:
            error_message = e.content.decode(
                "utf-8",
                errors="replace"
            )
        except Exception:
            error_message = str(e)

        st.code(error_message)

    except Exception as e:

        st.error(
            "Unexpected error occurred."
        )

        st.exception(e)