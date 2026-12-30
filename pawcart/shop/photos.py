class PhotoError(Exception):
    pass


class Album:
    def __init__(self):
        self.photos = []  # [{"name": "rex.jpg", "size": 1000}], in order
        self.main = None  # name of the main photo

    def _index(self, name):
        for i, photo in enumerate(self.photos):
            if photo["name"] == name:
                return i
        return None

    def add(self, name, size):
        if not name.lower().endswith((".jpg", ".jpeg", ".png")):
            raise PhotoError("Use a JPG or PNG file")
        if size > 5 * 1024 * 1024:
            raise PhotoError("Use a photo of 5 MB or less")
        i = self._index(name)
        if i is not None:
            self.photos[i] = {"name": name, "size": size}
            return
        if len(self.photos) >= 6:
            raise PhotoError("Delete a photo first")
        self.photos.append({"name": name, "size": size})
        if self.main is None:
            self.main = name

    def set_main(self, name):
        if self._index(name) is not None:
            self.main = name

    def delete(self, name):
        del self.photos[self._index(name)]
        if name == self.main:
            self.main = self.photos[0]["name"] if self.photos else None

    def move(self, name, position):
        if not 1 <= position <= len(self.photos):
            raise PhotoError("Choose a position in the album")
        photo = self.photos.pop(self._index(name))
        self.photos.insert(position - 1, photo)
