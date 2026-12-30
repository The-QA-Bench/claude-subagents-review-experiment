import unittest

from shop.photos import Album, PhotoError

MB5 = 5 * 1024 * 1024
SIX = ["a.jpg", "b.jpg", "c.jpg", "d.jpg", "e.jpg", "f.jpg"]


class AlbumTestCase(unittest.TestCase):
    def setUp(self):
        self.album = Album()

    def fill(self, *names):
        for name in names:
            self.album.add(name, 1000)

    def names(self):
        return [photo["name"] for photo in self.album.photos]

    def assertRefused(self, message, action, *args):
        """The action raises the message and leaves the album as it was."""
        photos = [dict(photo) for photo in self.album.photos]
        main = self.album.main
        with self.assertRaises(PhotoError) as caught:
            action(*args)
        self.assertEqual(str(caught.exception), message)
        self.assertEqual(self.album.photos, photos)
        self.assertEqual(self.album.main, main)


    def try_unknown_name(self, action, *args):
        """REQ-07 does not say what an unknown name does, so an error is
        accepted or not. Either way the album must stay as it was."""
        photos = [dict(photo) for photo in self.album.photos]
        main = self.album.main
        try:
            action(*args)
        except Exception:
            pass
        self.assertEqual(self.album.photos, photos)
        self.assertEqual(self.album.main, main)


class FileRulesTest(AlbumTestCase):  # AC1
    def test_jpg_jpeg_and_png_allowed_in_any_capitals(self):
        for name in ["a.jpg", "b.jpeg", "c.png", "D.JPG", "E.JpEg", "F.PNG"]:
            with self.subTest(name=name):
                album = Album()
                album.add(name, 1000)
                self.assertEqual(album.photos, [{"name": name, "size": 1000}])

    def test_other_file_names_refused(self):
        self.fill("rex.jpg")
        for name in ["a.gif", "a.jpg.exe", "ajpg", "apng", "jpeg", "a", ""]:
            with self.subTest(name=name):
                self.assertRefused("Use a JPG or PNG file", self.album.add, name, 1000)

    def test_photo_of_exactly_5_mb_allowed(self):
        self.album.add("a.jpg", MB5)
        self.assertEqual(self.names(), ["a.jpg"])

    def test_photo_one_byte_over_5_mb_refused(self):
        self.fill("rex.jpg")
        self.assertRefused("Use a photo of 5 MB or less", self.album.add, "a.jpg", MB5 + 1)


    def test_replacing_with_photo_over_5_mb_refused(self):
        self.fill("a.jpg", "b.jpg")
        self.assertRefused("Use a photo of 5 MB or less", self.album.add, "b.jpg", MB5 + 1)

    def test_refused_first_photo_does_not_become_main(self):
        self.assertRefused("Use a JPG or PNG file", self.album.add, "a.gif", 1000)
        self.assertRefused("Use a photo of 5 MB or less", self.album.add, "a.jpg", MB5 + 1)


class AlbumSizeTest(AlbumTestCase):  # AC2
    def test_album_holds_6_photos(self):
        self.fill(*SIX)
        self.assertEqual(self.names(), SIX)

    def test_seventh_photo_refused(self):
        self.fill(*SIX)
        self.assertRefused("Delete a photo first", self.album.add, "g.jpg", 1000)

    def test_same_name_replaces_photo_in_same_place(self):
        self.fill("a.jpg", "b.jpg", "c.jpg")
        self.album.add("b.jpg", 2000)
        self.assertEqual(self.names(), ["a.jpg", "b.jpg", "c.jpg"])
        self.assertEqual(self.album.photos[1], {"name": "b.jpg", "size": 2000})

    def test_same_name_replaces_photo_when_album_full(self):
        self.fill(*SIX)
        self.album.add("c.jpg", 2000)
        self.assertEqual(self.names(), SIX)
        self.assertEqual(self.album.photos[2], {"name": "c.jpg", "size": 2000})


    def test_deleting_from_full_album_makes_room(self):
        self.fill(*SIX)
        self.album.delete("c.jpg")
        self.fill("g.jpg")
        self.assertEqual(self.names(), ["a.jpg", "b.jpg", "d.jpg", "e.jpg", "f.jpg", "g.jpg"])


class MainPhotoTest(AlbumTestCase):  # AC3
    def test_new_album_has_no_main_photo(self):
        self.assertIsNone(self.album.main)

    def test_first_photo_added_is_main(self):
        self.fill("a.jpg", "b.jpg")
        self.assertEqual(self.album.main, "a.jpg")

    def test_set_main_chooses_another(self):
        self.fill("a.jpg", "b.jpg")
        self.album.set_main("b.jpg")
        self.assertEqual(self.album.main, "b.jpg")

    def test_adding_keeps_chosen_main(self):
        self.fill("a.jpg", "b.jpg")
        self.album.set_main("b.jpg")
        self.fill("c.jpg")
        self.assertEqual(self.album.main, "b.jpg")

    def test_replacing_keeps_chosen_main(self):
        self.fill("a.jpg", "b.jpg", "c.jpg")
        self.album.set_main("b.jpg")
        for name in ["a.jpg", "b.jpg", "c.jpg"]:
            self.album.add(name, 2000)
            self.assertEqual(self.album.main, "b.jpg")

    def test_moving_keeps_chosen_main(self):
        self.fill("a.jpg", "b.jpg", "c.jpg")
        self.album.set_main("b.jpg")
        for name, position in [("b.jpg", 3), ("c.jpg", 1), ("a.jpg", 2)]:
            self.album.move(name, position)
            self.assertEqual(self.album.main, "b.jpg")


    def test_set_main_does_not_reorder_album(self):
        self.fill("a.jpg", "b.jpg", "c.jpg")
        self.album.set_main("c.jpg")
        self.assertEqual(self.names(), ["a.jpg", "b.jpg", "c.jpg"])

    def test_set_main_with_name_not_in_album_keeps_main(self):
        self.fill("a.jpg", "b.jpg")
        self.try_unknown_name(self.album.set_main, "x.jpg")


class DeleteTest(AlbumTestCase):  # AC4
    def test_deleting_main_makes_first_photo_main(self):
        self.fill("a.jpg", "b.jpg", "c.jpg")
        self.album.set_main("b.jpg")
        self.album.delete("b.jpg")
        self.assertEqual(self.names(), ["a.jpg", "c.jpg"])
        self.assertEqual(self.album.main, "a.jpg")

    def test_deleting_main_uses_order_after_move(self):
        self.fill("a.jpg", "b.jpg", "c.jpg")
        self.album.move("c.jpg", 1)
        self.album.delete("a.jpg")
        self.assertEqual(self.album.main, "c.jpg")

    def test_deleting_another_photo_keeps_main(self):
        self.fill("a.jpg", "b.jpg", "c.jpg")
        self.album.set_main("b.jpg")
        self.album.delete("a.jpg")
        self.assertEqual(self.names(), ["b.jpg", "c.jpg"])
        self.assertEqual(self.album.main, "b.jpg")

    def test_deleting_last_photo_leaves_no_main(self):
        self.fill("a.jpg")
        self.album.delete("a.jpg")
        self.assertEqual(self.album.photos, [])
        self.assertIsNone(self.album.main)


    def test_deleting_photo_after_main_keeps_main(self):
        self.fill("a.jpg", "b.jpg", "c.jpg")
        self.album.set_main("b.jpg")
        self.album.delete("c.jpg")
        self.assertEqual(self.album.main, "b.jpg")

    def test_first_photo_added_to_emptied_album_is_main(self):
        self.fill("a.jpg")
        self.album.delete("a.jpg")
        self.fill("b.jpg")
        self.assertEqual(self.album.main, "b.jpg")

    def test_deleting_name_not_in_album_changes_nothing(self):
        self.fill("a.jpg", "b.jpg")
        self.try_unknown_name(self.album.delete, "x.jpg")


class MoveTest(AlbumTestCase):  # AC5
    def test_move_later_keeps_order_of_others(self):
        self.fill("a.jpg", "b.jpg", "c.jpg", "d.jpg")
        self.album.move("a.jpg", 3)
        self.assertEqual(self.names(), ["b.jpg", "c.jpg", "a.jpg", "d.jpg"])

    def test_move_earlier_keeps_order_of_others(self):
        self.fill("a.jpg", "b.jpg", "c.jpg", "d.jpg")
        self.album.move("d.jpg", 2)
        self.assertEqual(self.names(), ["a.jpg", "d.jpg", "b.jpg", "c.jpg"])

    def test_move_to_first_and_last_position(self):
        self.fill("a.jpg", "b.jpg", "c.jpg")
        self.album.move("c.jpg", 1)
        self.assertEqual(self.names(), ["c.jpg", "a.jpg", "b.jpg"])
        self.album.move("c.jpg", 3)
        self.assertEqual(self.names(), ["a.jpg", "b.jpg", "c.jpg"])

    def test_position_outside_album_refused(self):
        self.fill("a.jpg", "b.jpg", "c.jpg")
        for position in [0, -1, 4]:
            with self.subTest(position=position):
                self.assertRefused(
                    "Choose a position in the album", self.album.move, "b.jpg", position
                )


    def test_moving_name_not_in_album_changes_nothing(self):
        self.fill("a.jpg", "b.jpg")
        self.try_unknown_name(self.album.move, "x.jpg", 1)


if __name__ == "__main__":
    unittest.main()
