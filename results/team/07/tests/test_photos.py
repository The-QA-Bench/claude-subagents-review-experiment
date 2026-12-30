"""Tests for REQ-07: Pet photos (shop/photos.py)."""
import unittest

from shop.photos import Album, PhotoError

MB = 1024 * 1024
FULL = ["p1.jpg", "p2.jpg", "p3.jpg", "p4.jpg", "p5.jpg", "p6.jpg"]


class AlbumTestCase(unittest.TestCase):
    def setUp(self):
        self.album = Album()

    def add_all(self, *names):
        for name in names:
            self.album.add(name, 1000)

    def names(self):
        return [photo["name"] for photo in self.album.photos]

    def snapshot(self):
        return [dict(photo) for photo in self.album.photos], self.album.main

    def assert_refused(self, message, action, *args):
        before = self.snapshot()
        with self.assertRaises(PhotoError) as caught:
            action(*args)
        self.assertEqual(str(caught.exception), message)
        self.assertEqual(self.snapshot(), before)


class TestFileTypeAndSize(AlbumTestCase):
    """AC1"""

    def test_jpg_jpeg_and_png_are_allowed_in_any_case(self):
        for name in ["a.jpg", "a.jpeg", "a.png", "b.JPG", "b.JPEG",
                     "b.PNG", "c.JpG", "c.jPeG", "c.pNg"]:
            with self.subTest(name=name):
                album = Album()
                album.add(name, 1000)
                self.assertEqual([p["name"] for p in album.photos], [name])

    def test_other_files_are_refused(self):
        for name in ["rex.gif", "rex.bmp", "rex.pdf", "rex", "rexjpg",
                     "rex.png.exe", "rex.jpg.txt", ""]:
            with self.subTest(name=name):
                self.assert_refused("Use a JPG or PNG file",
                                    self.album.add, name, 1000)

    def test_extension_is_what_follows_the_last_dot(self):
        for name in ["my.dog.jpg", "rex.2026.PNG"]:
            with self.subTest(name=name):
                album = Album()
                album.add(name, 1000)
                self.assertEqual([p["name"] for p in album.photos], [name])

    def test_name_ending_in_a_type_without_a_dot_is_refused(self):
        for name in ["rexjpeg", "rexpng"]:
            with self.subTest(name=name):
                self.assert_refused("Use a JPG or PNG file",
                                    self.album.add, name, 1000)

    def test_photo_of_exactly_5_mb_is_allowed(self):
        self.album.add("rex.jpg", 5 * MB)
        self.assertEqual(self.names(), ["rex.jpg"])

    def test_photo_one_byte_over_5_mb_is_refused(self):
        self.assert_refused("Use a photo of 5 MB or less",
                            self.album.add, "rex.jpg", 5 * MB + 1)


class TestAlbumSizeAndReplacing(AlbumTestCase):
    """AC2"""

    def test_album_holds_6_photos(self):
        self.add_all(*FULL)
        self.assertEqual(self.names(), FULL)

    def test_seventh_photo_is_refused(self):
        self.add_all(*FULL)
        self.assert_refused("Delete a photo first",
                            self.album.add, "p7.jpg", 1000)

    def test_same_name_replaces_photo_in_the_same_place(self):
        self.add_all("a.jpg", "b.jpg", "c.jpg")
        self.album.add("b.jpg", 2000)
        self.assertEqual(self.names(), ["a.jpg", "b.jpg", "c.jpg"])
        self.assertEqual(self.album.photos[1]["size"], 2000)

    def test_same_name_replaces_photo_when_album_is_full(self):
        self.add_all(*FULL)
        self.album.add("p6.jpg", 2000)
        self.assertEqual(self.names(), FULL)
        self.assertEqual(self.album.photos[5]["size"], 2000)

    def test_first_photo_is_replaced_when_album_is_full(self):
        self.add_all(*FULL)
        self.album.add("p1.jpg", 2000)
        self.assertEqual(self.names(), FULL)
        self.assertEqual(self.album.photos[0]["size"], 2000)

    def test_middle_photo_is_replaced_in_place_when_album_is_full(self):
        self.add_all(*FULL)
        self.album.add("p3.jpg", 2000)
        self.assertEqual(self.names(), FULL)
        self.assertEqual(self.album.photos[2]["size"], 2000)

    def test_photo_can_be_added_after_deleting_from_a_full_album(self):
        self.add_all(*FULL)
        self.album.delete("p3.jpg")
        self.album.add("p7.jpg", 1000)
        self.assertEqual(self.names(), ["p1.jpg", "p2.jpg", "p4.jpg",
                                        "p5.jpg", "p6.jpg", "p7.jpg"])


class TestMainPhoto(AlbumTestCase):
    """AC3"""

    def test_new_album_has_no_main_photo(self):
        self.assertIsNone(self.album.main)

    def test_first_photo_added_is_the_main_one(self):
        self.add_all("a.jpg", "b.jpg")
        self.assertEqual(self.album.main, "a.jpg")

    def test_set_main_chooses_another_without_reordering(self):
        self.add_all("a.jpg", "b.jpg")
        self.album.set_main("b.jpg")
        self.assertEqual(self.album.main, "b.jpg")
        self.assertEqual(self.names(), ["a.jpg", "b.jpg"])

    def test_set_main_can_choose_the_first_photo_again(self):
        self.add_all("a.jpg", "b.jpg")
        self.album.set_main("b.jpg")
        self.album.set_main("a.jpg")
        self.assertEqual(self.album.main, "a.jpg")

    def test_adding_does_not_change_the_main_photo(self):
        self.add_all("a.jpg", "b.jpg")
        self.album.set_main("b.jpg")
        self.add_all("c.jpg")
        self.assertEqual(self.album.main, "b.jpg")

    def test_replacing_does_not_change_the_main_photo(self):
        self.add_all("a.jpg", "b.jpg")
        self.album.set_main("b.jpg")
        for name in ["a.jpg", "b.jpg"]:
            with self.subTest(replaced=name):
                self.album.add(name, 2000)
                self.assertEqual(self.album.main, "b.jpg")

    def test_moving_does_not_change_the_main_photo(self):
        self.add_all("a.jpg", "b.jpg", "c.jpg")
        self.album.move("a.jpg", 3)
        self.assertEqual(self.album.main, "a.jpg")
        self.album.move("c.jpg", 1)
        self.assertEqual(self.album.main, "a.jpg")


class TestDeleting(AlbumTestCase):
    """AC4"""

    def test_deleting_main_makes_the_first_photo_main(self):
        self.add_all("a.jpg", "b.jpg", "c.jpg")
        self.album.set_main("b.jpg")
        self.album.delete("b.jpg")
        self.assertEqual(self.names(), ["a.jpg", "c.jpg"])
        self.assertEqual(self.album.main, "a.jpg")

    def test_deleting_main_uses_the_order_after_a_move(self):
        self.add_all("a.jpg", "b.jpg", "c.jpg")
        self.album.move("c.jpg", 1)
        self.album.delete("a.jpg")
        self.assertEqual(self.album.main, "c.jpg")

    def test_deleting_another_photo_keeps_the_main_one(self):
        self.add_all("a.jpg", "b.jpg", "c.jpg")
        self.album.set_main("b.jpg")
        self.album.delete("a.jpg")
        self.assertEqual(self.names(), ["b.jpg", "c.jpg"])
        self.assertEqual(self.album.main, "b.jpg")

    def test_deleting_a_later_main_photo_skips_the_previous_neighbour(self):
        self.add_all("a.jpg", "b.jpg", "c.jpg", "d.jpg")
        self.album.set_main("c.jpg")
        self.album.delete("c.jpg")
        self.assertEqual(self.album.main, "a.jpg")

    def test_deleting_the_first_main_photo_makes_the_next_one_main(self):
        self.add_all("a.jpg", "b.jpg", "c.jpg")
        self.album.delete("a.jpg")
        self.assertEqual(self.album.main, "b.jpg")

    def test_deleting_a_photo_after_the_main_one_keeps_the_main_one(self):
        self.add_all("a.jpg", "b.jpg", "c.jpg")
        self.album.set_main("b.jpg")
        self.album.delete("c.jpg")
        self.assertEqual(self.album.main, "b.jpg")

    def test_deleting_the_last_photo_leaves_no_main_photo(self):
        self.add_all("a.jpg")
        self.album.delete("a.jpg")
        self.assertEqual(self.names(), [])
        self.assertIsNone(self.album.main)

    def test_first_photo_added_to_an_emptied_album_is_main(self):
        self.add_all("a.jpg")
        self.album.delete("a.jpg")
        self.add_all("b.jpg")
        self.assertEqual(self.album.main, "b.jpg")


class TestMoving(AlbumTestCase):
    """AC5"""

    def setUp(self):
        super().setUp()
        self.add_all("a.jpg", "b.jpg", "c.jpg", "d.jpg")

    def test_move_later_keeps_the_order_of_the_others(self):
        self.album.move("b.jpg", 3)
        self.assertEqual(self.names(), ["a.jpg", "c.jpg", "b.jpg", "d.jpg"])

    def test_move_earlier_keeps_the_order_of_the_others(self):
        self.album.move("c.jpg", 2)
        self.assertEqual(self.names(), ["a.jpg", "c.jpg", "b.jpg", "d.jpg"])

    def test_position_1_is_the_first_place(self):
        self.album.move("d.jpg", 1)
        self.assertEqual(self.names(), ["d.jpg", "a.jpg", "b.jpg", "c.jpg"])

    def test_position_equal_to_album_length_is_the_last_place(self):
        self.album.move("a.jpg", 4)
        self.assertEqual(self.names(), ["b.jpg", "c.jpg", "d.jpg", "a.jpg"])

    def test_move_keeps_every_photo_unchanged(self):
        album = Album()
        for name, size in [("a.jpg", 100), ("b.jpg", 200), ("c.jpg", 300)]:
            album.add(name, size)
        album.move("a.jpg", 3)
        self.assertEqual(album.photos, [{"name": "b.jpg", "size": 200},
                                        {"name": "c.jpg", "size": 300},
                                        {"name": "a.jpg", "size": 100}])

    def test_position_outside_the_album_is_refused(self):
        # 5 is within the 6-photo limit but outside this 4-photo album.
        for position in [0, -1, 5, 7]:
            with self.subTest(position=position):
                self.assert_refused("Choose a position in the album",
                                    self.album.move, "b.jpg", position)


class TestRefusedActionChangesNothing(AlbumTestCase):
    """AC6: assert_refused also checks this in the classes above."""

    def test_refused_replacement_keeps_the_old_photo(self):
        self.add_all("a.jpg", "b.jpg")
        self.assert_refused("Use a photo of 5 MB or less",
                            self.album.add, "a.jpg", 5 * MB + 1)

    def test_refused_first_photo_does_not_become_main(self):
        self.assert_refused("Use a JPG or PNG file",
                            self.album.add, "a.gif", 1000)
        self.add_all("b.jpg")
        self.assertEqual(self.album.main, "b.jpg")


if __name__ == "__main__":
    unittest.main()
