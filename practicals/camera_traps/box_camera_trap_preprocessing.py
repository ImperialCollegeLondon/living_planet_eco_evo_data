"""Python script to preprocess uploaded camera trap imagery:

- Applies time offsets for incorrect camera clock setups.
- Renames image files to site_date_time name tags in situ, adding old name and datetime
  to Box description metadata.
- Compiles data frames of sites and imagery for inclusion in safedata template

Relies on Box developer tokens, which only last for one hour, so probably need run bit
by bit, replacing tokens as required.
"""

import datetime
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from box_sdk_gen import (
    BoxClient,
    BoxDeveloperTokenAuth,
)

# Configuration ------------------------------------------------------------------------
token = "insert-developer-token-here"
source_folder = "427032059357"
# --------------------------------------------------------------------------------------

# Developer token authentication
auth = BoxDeveloperTokenAuth(token=token)
client = BoxClient(auth=auth)
print(f"Authenticated user is: {client.users.get_user_me().name}")

# Get the input folder
input_sites = client.folders.get_folder_items(source_folder)


# Correcting camera datetime setting problems
@dataclass
class TimeOffset:
    site: str
    newer_than: np.datetime64
    older_than: np.datetime64
    offset: np.timedelta64


offsets = {
    # Site 331, redeployed with later dates okay, but early ones have month/day. No
    # deployment recorded, so assuming that first field image at 2026-06-10 10:04:45 BST
    # is just the date error with the correct time:
    #    np.datetime64("2026-10-06 10:04:45") - np.datetime64("2026-06-10 10:04:45")
    "331": TimeOffset(
        site="331",
        newer_than=np.datetime64("2026-06-01 00:00:00"),
        older_than=np.datetime64("2026-10-01 00:00:00"),
        offset=np.timedelta64(10195200, "s"),
    ),
    # All datetimes all recorded starting 2023-01-01. Maybe camera defaulting to
    # 2023-01-01 on startup and not set. Deployment data recorded:
    #     np.datetime64("2026-10-06T13:44:00") - np.datetime64("2023-01-01T00:50:18")
    "312": TimeOffset(
        site="331",
        newer_than=np.datetime64("2023-01-01 00:00:00"),
        older_than=np.datetime64("2024-01-01 00:00:00"),
        offset=np.timedelta64(118760022, "s"),
    ),
    # All datetimes all recorded starting 2026-06-10 22:27, so month/day and AM/PM
    # error. Deployment data recorded:
    #     np.datetime64("2026-10-06T11:13:00") - np.datetime64("2026-06-10T22:27:00")
    "223": TimeOffset(
        site="331",
        newer_than=np.datetime64("2026-06-10 00:00:00"),
        older_than=np.datetime64("2026-10-01 00:00:00"),
        offset=np.timedelta64(10154760, "s"),
    ),
    # All datetimes all recorded starting 2027-06-17T13:15:18, with deployment recorded
    # as 2026-06-10T10:40:00, so wrong year, month/day _and_ time errors. Sheesh.
    #     np.datetime64("2026-06-10T22:27:00") - np.datetime64("2027-06-17T13:15:18")
    "121": TimeOffset(
        site="331",
        newer_than=np.datetime64("2027-06-10 00:00:00"),
        older_than=np.datetime64("2027-10-01 00:00:00"),
        offset=np.timedelta64(-32107698, "s"),
    ),
}


file_data = []

sites = input_sites.entries

for site in sites:
    print(site.name)
    marker = None

    if site.name in offsets:
        print("Applying offset")
        offset = offsets[site.name]
    else:
        offset = None

    # First collate the full list of files to be moved or deleted - do this before any
    # processing to avoid the possibility of renamed files sneaking back into the folder
    # iteration.
    delete = []
    move = []

    while True:
        # Iterate over images
        images = client.folders.get_folder_items(
            site.id, fields="name,content_modified_at", usemarker=True, marker=marker
        )

        for i in images.entries:
            # Skip hidden and non-video files
            if i.name.startswith(".") or Path(i.name).suffix.upper() not in [
                ".AVI",
                ".MOV",
                ".MP4",
            ]:
                delete.append(i)
            else:
                move.append(i)

        if images.next_marker is None:
            break

        marker = images.next_marker

    for file in delete:
        print(f"Deleting {file.name}")
        client.files.delete_file_by_id(file.id)
        continue

    for file in move:
        # Files are timestamped with the modification datetime from the camera, but
        # saved in an odd timezone, so force to UTC and drop timezone information
        # from formatted string
        original_timestamp = timestamp = file.content_modified_at.astimezone(
            datetime.UTC
        ).replace(tzinfo=None)

        # Apply offset if needed for this image
        if (
            offset is not None
            and timestamp > offset.newer_than
            and timestamp < offset.older_than
        ):
            timestamp += offset.offset

        new_name = f"{site.name}_{timestamp.isoformat()}{Path(file.name).suffix}"

        # Move the file to its new  and name with description to record change
        print(f"Renaming {file.name} to {new_name}")
        client.files.update_file_by_id(
            file_id=file.id,
            name=new_name,
            description=f"Original name: {file.name}\nOriginal timestamp: {original_timestamp}",
        )

        file_data.append({
            "OldFilename": file.name,
            "Filename": new_name,
            "Station": site.name,
            "Datetime": timestamp,
            "OriginalDatetime": original_timestamp,
            "Offset": offset is not None,
        })


data = pd.DataFrame(file_data)
data.to_csv("Camera_trap_file_data.csv")
