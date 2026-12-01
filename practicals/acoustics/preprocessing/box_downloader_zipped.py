"""Python script to download acoustic files from Box.

This script uses the ZIP download functionality to stream zipped site directories from a
focal folder. This script uses a box developer token - these are short lived (1 hour)
but I'm hoping as long as they are valid when the download starts then it is allowed to
run to completion.
"""

import os
from pathlib import Path

from box_sdk_gen import (
    BoxClient,
    BoxDeveloperTokenAuth,
    CreateZipDownloadItems,
    DownloadZipItemsTypeField,
)

# Configuration ------------------------------------------------------------------------
output_path = Path("/rds/general/user/dorme/home/acoustics_2026")
token = "insert-developer-token-here"
box_root_directory_id = "437155837291"
track_progress = False
# --------------------------------------------------------------------------------------

# Developer token authentication
auth = BoxDeveloperTokenAuth(token=token)
client = BoxClient(auth=auth)
print(f"Authenticated user is: {client.users.get_user_me().name}")

# Get list of sites and pick one for this job
sites = client.folders.get_folder_items(box_root_directory_id).entries
index = int(os.getenv("PBS_ARRAY_INDEX"))
site = sites[index]

# Create the output file for the zip name
print(site.name)
zip_name = f"{site.name}.zip"
site_dir = output_path / zip_name

# Stream the zipped file to the path in chunks
chunk_size = 10 * (1024**2)

if not track_progress:
    with open(site_dir, "wb") as file:
        stream = client.zip_downloads.download_zip(
            [
                CreateZipDownloadItems(
                    id=site.id, type=DownloadZipItemsTypeField.FOLDER
                ),
            ],
            download_file_name=zip_name,
        )

        # Continue writing chunks to the file until the stream is empty.
        while chunk := stream.read(1024**2):
            file.write(chunk)

else:
    # Stream the zipped file to the path in chunks with more reporting
    chunk_number = 0

    # Get the download URL and use it to stream the ZIP file, polling the status to track
    # progress and any errors.
    download_urls = client.zip_downloads.create_zip_download(
        [
            CreateZipDownloadItems(id=site.id, type=DownloadZipItemsTypeField.FOLDER),
        ],
        download_file_name=zip_name,
    )

    stream = client.zip_downloads.get_zip_download_content(download_urls.download_url)

    with open(site_dir, "wb") as file:
        # Continue writing chunks to the file until the stream is empty.
        while chunk_data := stream.read(chunk_size):
            chunk_number += 1
            file.write(chunk_data)

            print(
                f"{chunk_number}: {status.downloaded_file_count} of "
                f"{status.total_file_count}, {status.state}",
                flush=True,
            )
