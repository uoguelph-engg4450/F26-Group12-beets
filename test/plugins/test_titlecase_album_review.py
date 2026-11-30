"""Focused album-mode review tests, generated with Codex for Assignment 4."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest
from mediafile import MediaFile

from beets.dbcore.query import InvalidQueryError
from beets.library import Album, Item
from beets.test.helper import PluginTestHelper


class TestTitlecaseAlbumReview(PluginTestHelper):
    plugin = "titlecase"
    preload_plugin = False

    def _album(self, name="first album", files=False, **values):
        self.config["import"]["write"] = False
        (self.temp_path / name).mkdir(parents=True, exist_ok=True)
        tracks = []
        for index in range(2):
            data = {
                "album": name,
                "albumartist": "the album artist",
                "albumartists": ["first artist", "the second artist"],
                "artist": f"track artist {index}",
                "title": f"track title {index}",
                "year": 2020,
                **values,
            }
            if files:
                item = self.add_item_fixture(**data)
                item.write()
                item.store()
            else:
                item = self.create_item(
                    path=self.temp_path / name / f"{index}.mp3", **data
                )
            tracks.append(item)
        return self.lib.add_album(tracks)

    @pytest.mark.parametrize("flag", ["-a", "--album"])
    def test_album_and_all_tracks_inherit_configured_metadata(self, flag):
        album = self._album(albumartist_credit="credited artist")
        singleton = self.add_item(album="singleton album")
        before = {item.id: dict(item) for item in album.items()}
        with self.configure_plugin(
            {
                "fields": [
                    "album",
                    "albumartist",
                    "albumartists",
                    "albumartist_credit",
                ]
            }
        ):
            self.run_command("titlecase", flag)
        stored = self.lib.get_album(album.id)
        expected = {
            "album": "First Album",
            "albumartist": "The Album Artist",
            "albumartists": ["First Artist", "The Second Artist"],
            "albumartist_credit": "Credited Artist",
        }
        for field, value in expected.items():
            assert stored[field] == value
        for item in stored.items():
            for field, value in expected.items():
                assert item[field] == value
            for field in ["title", "artist", "path", "year", "album_id"]:
                assert item[field] == before[item.id][field]
        assert self.lib.get_item(singleton.id).album == "singleton album"

    @pytest.mark.parametrize(
        "query_kind",
        ["none", "id", "album", "artist", "and", "path", "bare_path"],
    )
    def test_album_query_selection(self, query_kind):
        selected = self._album("first album")
        other = self._album(
            "second album", albumartist="another artist", year=2021
        )
        queries = {
            "none": [],
            "id": [f"id:{selected.id}"],
            "album": ["album:first"],
            "artist": ["albumartist:the album artist"],
            "and": ["albumartist:the album artist", "year:2020"],
            "path": [f"path:{self.temp_path / 'first album'}"],
            "bare_path": [str(self.temp_path / "first album")],
        }
        with self.configure_plugin({"fields": ["album"]}):
            self.run_command("titlecase", "-a", *queries[query_kind])
        assert self.lib.get_album(selected.id).album == "First Album"
        expected_other = (
            "Second Album" if query_kind == "none" else "second album"
        )
        assert self.lib.get_album(other.id).album == expected_other
        assert all(item.album == "First Album" for item in selected.items())
        assert all(item.album == expected_other for item in other.items())

    def test_only_configured_album_fields_change(self):
        album = self._album()
        with self.configure_plugin(
            {"fields": ["albumartist", "title", "artist"]}
        ):
            self.run_command("titlecase", "-a")
        assert self.lib.get_album(album.id).album == "first album"
        for item in album.items():
            assert item.album == "first album"
            assert item.albumartist == "The Album Artist"
            assert item.title.startswith("track title")
            assert item.artist.startswith("track artist")

    @pytest.mark.parametrize(
        "fields,values",
        [
            ([], {}),
            (
                ["album", "albumartist", "albumartists"],
                {"album": "", "albumartist": "", "albumartists": []},
            ),
            (["year", "missing_field"], {}),
            (["album"], {"album": "First Album"}),
        ],
    )
    def test_empty_missing_numeric_and_unchanged_fields(self, fields, values):
        values = values.copy()
        name = values.pop("album", "first album")
        album = self._album(name, **values)
        before_album = dict(self.lib.get_album(album.id))
        before_tracks = [dict(item) for item in album.items()]
        with self.configure_plugin({"fields": fields}):
            self.run_command("titlecase", "-a")
        assert dict(self.lib.get_album(album.id)) == before_album
        assert [dict(item) for item in album.items()] == before_tracks

    def test_configured_rules_and_flexible_album_field_propagate(self):
        album = self._album("björk and dj - next part", albumartist="d’angelo")
        album["review_note"] = "special note"
        album.store()
        with self.configure_plugin(
            {
                "fields": ["album", "albumartist", "review_note"],
                "preserve": ["DJ", "D'Angelo"],
                "replace": [("’", "'")],
                "separators": ["-"],
                "force_lowercase": True,
            }
        ):
            self.run_command("titlecase", "-a")
        for model in [self.lib.get_album(album.id), *album.items()]:
            assert model.album == "Björk and DJ - Next Part"
            assert model.albumartist == "D'Angelo"
            assert model["review_note"] == "Special Note"

    @pytest.mark.parametrize("empty", [False, True])
    def test_no_matching_albums(self, capsys, empty):
        if not empty:
            album = self._album()
        with (
            self.configure_plugin({"fields": ["album"]}),
            patch.object(Album, "store") as store,
            patch.object(Item, "try_write") as write,
        ):
            self.run_command("titlecase", "-a", "album:missing")
        assert "No matching albums." in capsys.readouterr().out
        store.assert_not_called()
        write.assert_not_called()
        if not empty:
            assert self.lib.get_album(album.id).album == "first album"

    def test_invalid_query_leaves_album_and_tracks_unchanged(self):
        album = self._album()
        before = [dict(item) for item in album.items()]
        with (
            self.configure_plugin({"fields": ["album"]}),
            patch.object(Album, "store") as store,
            patch.object(Item, "try_write") as write,
            pytest.raises(InvalidQueryError),
        ):
            self.run_command("titlecase", "-a", "year:not-a-number")
        store.assert_not_called()
        write.assert_not_called()
        assert self.lib.get_album(album.id).album == "first album"
        assert [dict(item) for item in album.items()] == before

    @pytest.mark.parametrize("write_tags", [False, True])
    def test_real_tags_respect_write_setting_and_paths_do_not_move(
        self, write_tags
    ):
        album = self._album(files=True)
        before = {
            item.id: (item.path, Path(item.filepath).read_bytes())
            for item in album.items()
        }
        self.config["import"]["write"] = write_tags
        with self.configure_plugin({"fields": ["album", "albumartist"]}):
            self.run_command("titlecase", "-a")
        for item in album.items():
            assert item.album == "First Album"
            assert item.albumartist == "The Album Artist"
            assert item.path == before[item.id][0]
            tags = MediaFile(item.filepath)
            assert tags.album == (
                "First Album" if write_tags else "first album"
            )
            assert tags.albumartist == (
                "The Album Artist" if write_tags else "the album artist"
            )
            assert tags.title == item.title
            if not write_tags:
                assert Path(item.filepath).read_bytes() == before[item.id][1]

    def test_missing_file_reports_error_and_continues(self, capsys):
        album = self._album(files=True)
        first, second = list(album.items())
        first.path = self.temp_path / "missing.mp3"
        first.store()
        self.config["import"]["write"] = True
        with self.configure_plugin({"fields": ["album"]}):
            self.run_command("titlecase", "-a")
        assert "error" in capsys.readouterr().err.lower()
        assert all(item.album == "First Album" for item in album.items())
        assert MediaFile(second.filepath).album == "First Album"

    def test_album_preview_does_not_store_write_or_mutate_files(self, capsys):
        album = self._album(files=True)
        before_album = dict(self.lib.get_album(album.id))
        before_tracks = [dict(item) for item in album.items()]
        before_files = {
            item.id: Path(item.filepath).read_bytes() for item in album.items()
        }
        self.config["import"]["write"] = True
        with (
            self.configure_plugin({"fields": ["album", "albumartists"]}),
            patch.object(Album, "store") as album_store,
            patch.object(Item, "store") as item_store,
            patch.object(Item, "try_write") as try_write,
            patch.object(Item, "write") as write,
        ):
            self.run_command("titlecase", "-a", "-p", f"id:{album.id}")
        output = capsys.readouterr().out
        assert "Preview album:" in output
        assert "'first album' -> 'First Album'" in output
        assert "['First Artist', 'The Second Artist']" in output
        for method in [album_store, item_store, try_write, write]:
            method.assert_not_called()
        assert dict(self.lib.get_album(album.id)) == before_album
        assert [dict(item) for item in album.items()] == before_tracks
        assert all(
            Path(item.filepath).read_bytes() == before_files[item.id]
            for item in album.items()
        )

    def test_tag_write_persists_track_mtime(self):
        album = self._album(files=True)
        for item in album.items():
            item.mtime = 1
            item.store()
        self.config["import"]["write"] = True
        with self.configure_plugin({"fields": ["album"]}):
            self.run_command("titlecase", "-a")
        for item in album.items():
            assert item.mtime == item.current_mtime()
