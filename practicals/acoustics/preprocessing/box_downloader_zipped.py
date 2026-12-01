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

# Stream the zipped file to the path in 1MB chunks
with open(site_dir, "wb") as file:
    stream = client.zip_downloads.download_zip(
        [
            CreateZipDownloadItems(id=site.id, type=DownloadZipItemsTypeField.FOLDER),
        ],
        download_file_name=zip_name,
    )

    while stream:
        file.write(stream.read(1024**2))
