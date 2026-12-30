"""Tests for REQ-07: Pet photos."""

import copy
import unittest

from shop.photos import Album, PhotoError

LIMIT = 5 * 1024 * 1024


class AlbumTestCase(unittest.TestCase):
    def setUp(self):
        self.album = Album()

    def fill(self, count):
        names = [f"photo{i}.jpg" for i in range(1, count + 1)]
        for name in names:
            self.album.add(name, 1000)
        return names

    def names(self):
        return [photo["name"] for photo in self.album.photos]

    def assert_refused(self, message, action, *args):
        """The action shows the message and changes nothing (AC6)."""
        photos = copy.deepcopy(self.album.photos)
        main = self.album.main
        with self.assertRaises(PhotoError) as caught:
            action(*args)
        self.assertEqual(str(caught.exception), message)
        self.assertEqual(self.album.photos, photos)
        self.assertEqual(self.album.main, main)


class FileTypeAndSizeTests(AlbumTestCase):
    def test_jpg_jpeg_and_png_are_allowed_in_any_capitals(self):
        for name in ("a.jpg", "b.jpeg", "c.png", "d.JPG", "e.JpEg", "f.PNG"):
            with self.subTest(name=name):
                album = Album()
                album.add(name, 1000)
                self.assertEqual(album.photos, [{"name": name, "size": 1000}])

    def test_other_file_types_are_refused(self):
        self.fill(2)
        for name in ("a.gif", "a.bmp", "a.jpg.exe", "ajpg", "apng", "a", ""):
            with self.subTest(name=name):
                self.assert_refused(
                    "Use a JPG or PNG file", self.album.add, name, 1000
                )

    def test_photo_of_exactly_5_mb_is_allowed(self):
        self.album.add("rex.jpg", LIMIT)
        self.assertEqual(self.album.photos, [{"name": "rex.jpg", "size": LIMIT}])

    def test_photo_one_byte_over_5_mb_is_refused(self):
        self.fill(2)
        self.assert_refused(
            "Use a photo of 5 MB or less", self.album.add, "rex.jpg", LIMIT + 1
        )


class AlbumSizeAndReplaceTests(AlbumTestCase):
    def test_album_holds_6_photos(self):
        names = self.fill(6)
        self.assertEqual(self.names(), names)

    def test_seventh_photo_is_refused(self):
        self.fill(6)
        self.assert_refused(
            "Delete a photo first", self.album.add, "extra.jpg", 1000
        )

    def test_same_name_replaces_photo_in_same_place(self):
        names = self.fill(3)
        self.album.add("photo2.jpg", 2000)
        self.assertEqual(self.names(), names)
        self.assertEqual(self.album.photos[1], {"name": "photo2.jpg", "size": 2000})

    def test_same_name_replaces_photo_when_album_is_full(self):
        names = self.fill(6)
        self.album.add("photo4.jpg", 2000)
        self.assertEqual(self.names(), names)
        self.assertEqual(self.album.photos[3]["size"], 2000)

    def test_oversized_replacement_keeps_the_old_photo(self):
        self.fill(6)
        self.assert_refused(
            "Use a photo of 5 MB or less",
            self.album.add, "photo4.jpg", LIMIT + 1,
        )


class MainPhotoTests(AlbumTestCase):
    def test_new_album_has_no_main_photo(self):
        self.assertIsNone(self.album.main)

    def test_first_photo_added_is_main(self):
        self.fill(3)
        self.assertEqual(self.album.main, "photo1.jpg")

    def test_set_main_chooses_another_photo(self):
        self.fill(3)
        self.album.set_main("photo3.jpg")
        self.assertEqual(self.album.main, "photo3.jpg")

    def test_adding_a_photo_keeps_the_chosen_main(self):
        self.fill(3)
        self.album.set_main("photo2.jpg")
        self.album.add("new.jpg", 1000)
        self.assertEqual(self.album.main, "photo2.jpg")

    def test_replacing_the_main_or_another_photo_keeps_the_main(self):
        self.fill(3)
        self.album.set_main("photo2.jpg")
        for name in ("photo2.jpg", "photo1.jpg"):
            with self.subTest(replaced=name):
                self.album.add(name, 2000)
                self.assertEqual(self.album.main, "photo2.jpg")

    def test_moving_the_main_or_another_photo_keeps_the_main(self):
        self.fill(3)
        self.album.set_main("photo2.jpg")
        for name, position in (("photo2.jpg", 3), ("photo3.jpg", 1)):
            with self.subTest(moved=name):
                self.album.move(name, position)
                self.assertEqual(self.album.main, "photo2.jpg")


class DeleteTests(AlbumTestCase):
    def test_deleting_main_makes_the_now_first_photo_main(self):
        self.fill(4)
        self.album.set_main("photo3.jpg")
        self.album.delete("photo3.jpg")
        self.assertEqual(self.names(), ["photo1.jpg", "photo2.jpg", "photo4.jpg"])
        self.assertEqual(self.album.main, "photo1.jpg")

    def test_deleting_main_when_it_is_first_makes_the_second_main(self):
        self.fill(3)
        self.album.delete("photo1.jpg")
        self.assertEqual(self.album.main, "photo2.jpg")

    def test_new_main_follows_the_order_after_a_move(self):
        self.fill(3)
        self.album.move("photo3.jpg", 1)
        self.album.delete("photo1.jpg")
        self.assertEqual(self.album.main, "photo3.jpg")

    def test_deleting_another_photo_keeps_the_main(self):
        self.fill(3)
        self.album.set_main("photo2.jpg")
        self.album.delete("photo1.jpg")
        self.assertEqual(self.names(), ["photo2.jpg", "photo3.jpg"])
        self.assertEqual(self.album.main, "photo2.jpg")

    def test_deleting_the_last_photo_leaves_no_main(self):
        self.fill(1)
        self.album.delete("photo1.jpg")
        self.assertEqual(self.album.photos, [])
        self.assertIsNone(self.album.main)

    def test_first_photo_added_to_an_emptied_album_is_main(self):
        self.fill(1)
        self.album.delete("photo1.jpg")
        self.album.add("new.jpg", 1000)
        self.assertEqual(self.album.main, "new.jpg")


class MoveTests(AlbumTestCase):
    def test_move_to_each_position_keeps_the_order_of_the_others(self):
        expected = {
            1: ["photo2.jpg", "photo1.jpg", "photo3.jpg", "photo4.jpg"],
            2: ["photo1.jpg", "photo2.jpg", "photo3.jpg", "photo4.jpg"],
            3: ["photo1.jpg", "photo3.jpg", "photo2.jpg", "photo4.jpg"],
            4: ["photo1.jpg", "photo3.jpg", "photo4.jpg", "photo2.jpg"],
        }
        for position, order in expected.items():
            with self.subTest(position=position):
                self.album = Album()
                self.fill(4)
                self.album.move("photo2.jpg", position)
                self.assertEqual(self.names(), order)

    def test_position_outside_the_album_is_refused(self):
        self.fill(3)
        for position in (-1, 0, 4):
            with self.subTest(position=position):
                self.assert_refused(
                    "Choose a position in the album",
                    self.album.move, "photo2.jpg", position,
                )


if __name__ == "__main__":
    unittest.main()
