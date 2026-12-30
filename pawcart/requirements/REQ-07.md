# REQ-07: Pet photos

As a pet owner, I want to manage photos of my pet, so that my profile looks nice.

Code: `shop/photos.py`

## Acceptance criteria

- **AC1.** JPG, JPEG and PNG files are allowed, whatever the capital letters. Otherwise: "Use a JPG or PNG file". A photo can be up to and including 5 MB (5 × 1024 × 1024 bytes). Larger: "Use a photo of 5 MB or less".
- **AC2.** An album holds 6 photos. One more shows "Delete a photo first". Adding a file name that is already in the album replaces that photo, in the same place, even when the album is full.
- **AC3.** The first photo added is the main one. `set_main` chooses another. Adding, replacing or moving photos doesn't change which photo is the main one.
- **AC4.** When the main photo is deleted, the photo that is now first becomes the main one. Deleting another photo doesn't change it. With no photos left there is no main photo.
- **AC5.** `move` puts a photo at a new position, counting from 1. The others keep their order. A position outside the album shows "Choose a position in the album".
- **AC6.** A refused action changes nothing.
