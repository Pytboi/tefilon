import PIL.Image

import siddur_build.build_app_texts


def _picture(color):
    return PIL.Image.new("RGBA", (8, 8), color)


def test_a_picture_with_the_same_pixels_is_not_written_again(tmp_path):
    path = tmp_path / "picture.png"
    _picture((1, 2, 3, 255)).save(path, compress_level=0)
    stored = path.read_bytes()
    siddur_build.build_app_texts.save_image(_picture((1, 2, 3, 255)), path)
    assert path.read_bytes() == stored


def test_a_picture_that_changed_is_written(tmp_path):
    path = tmp_path / "picture.png"
    siddur_build.build_app_texts.save_image(_picture((1, 2, 3, 255)), path)
    siddur_build.build_app_texts.save_image(_picture((9, 9, 9, 255)), path)
    with PIL.Image.open(path) as stored:
        assert stored.getpixel((0, 0)) == (9, 9, 9, 255)
