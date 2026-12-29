import json
import unittest
import warnings
from copy import deepcopy
from pathlib import Path

from pydantic import ValidationError

from iiif_prezi3 import (AccompanyingCanvas, Annotation, AnnotationBody,
                         AnnotationCollection, AnnotationPage, Canvas,
                         Collection, LinkedResource, Manifest,
                         PlaceholderCanvas, Provider, Range, TextualBody)


class AddSeeAlsoTest(unittest.TestCase):

    def setUp(self):
        self.base = "https://example.org/iiif"
        self.linked_resource = LinkedResource(
            id=f"{self.base}/metadata/1",
            type="Dataset",
            label={"en": ["Item Metadata"]},
            format="application/json"
        )
        self.other_linked_resource = LinkedResource(
            id=f"{self.base}/metadata/2",
            type="Dataset",
            label={"en": ["Other Metadata"]},
            format="application/json"
        )
        self.collection = Collection(label="test label")
        self.manifest = Manifest(label="test label")
        self.canvas = Canvas(id=f"{self.base}/canvas/1")
        self.ac_canvas = AccompanyingCanvas(id=f"{self.base}/canvas/2", type="Canvas")
        self.ph_canvas = PlaceholderCanvas(id=f"{self.base}/canvas/3", type="Canvas")
        self.provider = Provider(id=f"{self.base}/provider/1", label="test provider")

    def test_add_see_also_to_collection(self):
        self.collection.add_see_also(self.linked_resource)
        self.assertEqual(self.collection.seeAlso.root, [self.linked_resource])

    def test_add_see_also_to_manifest(self):
        self.manifest.add_see_also(self.linked_resource)
        self.assertEqual(self.manifest.seeAlso.root, [self.linked_resource])

    def test_add_see_also_to_canvas(self):
        self.canvas.add_see_also(self.linked_resource)
        self.assertEqual(self.canvas.seeAlso.root, [self.linked_resource])

    def test_add_see_also_to_accompanying_canvas(self):
        self.ac_canvas.add_see_also(self.linked_resource)
        self.assertEqual(self.ac_canvas.seeAlso.root, [self.linked_resource])

    def test_add_see_also_to_placeholder_canvas(self):
        self.ph_canvas.add_see_also(self.linked_resource)
        self.assertEqual(self.ph_canvas.seeAlso.root, [self.linked_resource])

    def test_add_see_also_to_provider(self):
        self.provider.add_see_also(self.linked_resource)
        self.assertEqual(self.provider.seeAlso.root, [self.linked_resource])

    def test_add_multiple_see_also(self):
        self.manifest.add_see_also(self.linked_resource)
        self.manifest.add_see_also(self.other_linked_resource)
        self.assertEqual(
            self.manifest.seeAlso.root,
            [self.linked_resource, self.other_linked_resource]
        )

    def test_add_see_also_preserves_existing_entries_set_directly(self):
        self.manifest.seeAlso = [self.linked_resource]
        self.manifest.add_see_also(self.other_linked_resource)
        self.assertEqual(
            self.manifest.seeAlso.root,
            [self.linked_resource, self.other_linked_resource]
        )

    def test_add_invalid_instance_to_see_also(self):
        with self.assertRaises(TypeError):
            self.manifest.add_see_also(self.collection)


class SeeAlsoResourceModelsTest(unittest.TestCase):
    """Retain and validate metadata links on the resources in issue #320."""

    models = (Range, Annotation, AnnotationPage, AnnotationCollection,
              AnnotationBody, TextualBody)

    def setUp(self):
        fixture = Path(__file__).parent / "fixtures" / "see_also_resources.json"
        self.examples = json.loads(fixture.read_text())
        self.other_link = {
            "id": "https://example.org/metadata/2",
            "type": "Dataset",
            "format": "text/xml",
        }

    def test_constructor_and_round_trip_preserve_links(self):
        for model in self.models:
            with self.subTest(model=model.__name__):
                example = self.examples[model.__name__]
                resource = model(**example)
                with warnings.catch_warnings():
                    warnings.simplefilter("error", UserWarning)
                    data = json.loads(resource.json())
                self.assertEqual(data["seeAlso"], example["seeAlso"])
                self.assertEqual(json.loads(model(**data).json()), data)

    def test_assignment_validates_and_serializes_links(self):
        for model in self.models:
            with self.subTest(model=model.__name__):
                example = deepcopy(self.examples[model.__name__])
                links = example.pop("seeAlso")
                resource = model(**example)
                resource.seeAlso = links
                self.assertEqual(json.loads(resource.json())["seeAlso"], links)

    def test_helper_adds_links_to_missing_and_existing_lists(self):
        for model in self.models:
            for has_links in (False, True):
                with self.subTest(model=model.__name__, has_links=has_links):
                    example = deepcopy(self.examples[model.__name__])
                    expected = example["seeAlso"] if has_links else []
                    if not has_links:
                        example.pop("seeAlso")
                    resource = model(**example)
                    last_link = {**self.other_link, "id": "https://example.org/metadata/3"}
                    for link in (self.other_link, last_link):
                        resource.add_see_also(LinkedResource(**link))
                        expected = [*expected, link]
                        data = json.loads(resource.json())
                        self.assertEqual(data["seeAlso"], expected)
                        resource = model(**data)
                    with self.assertRaises(TypeError):
                        resource.add_see_also(self.other_link)
                    self.assertEqual(json.loads(resource.json())["seeAlso"], expected)

    def test_invalid_links_are_rejected_by_constructor_and_assignment(self):
        invalid_links = [
            ({"id": "not a URI", "type": "Dataset"}, "url_parsing"),
            ({"id": "https://example.org/metadata/1", "type": 123}, "string_type"),
            ({"id": "https://example.org/metadata/1"}, "missing"),
            ({"id": "https://example.org/metadata/1", "type": "Dataset", "format": 123}, "string_type"),
        ]
        for model in self.models:
            for link, error_type in invalid_links:
                with self.subTest(model=model.__name__, link=link):
                    example = deepcopy(self.examples[model.__name__])
                    example["seeAlso"] = [link]
                    with self.assertRaises(ValidationError) as raised:
                        model(**example)
                    self.assertEqual(raised.exception.errors()[0]["type"], error_type)

                    example.pop("seeAlso")
                    resource = model(**example)
                    with self.assertRaises(ValidationError) as raised:
                        resource.seeAlso = [link]
                    self.assertEqual(raised.exception.errors()[0]["type"], error_type)
                    self.assertNotIn("seeAlso", json.loads(resource.json()))

    def test_unrelated_attributes_remain_invalid(self):
        for model in self.models:
            with self.subTest(model=model.__name__):
                resource = model(**self.examples[model.__name__])
                with self.assertRaises(ValidationError) as raised:
                    resource.unrelated_property = "not allowed"
                self.assertEqual(raised.exception.errors()[0]["type"], "no_such_attribute")

    def test_nested_annotation_and_body_links_survive_loading(self):
        page = deepcopy(self.examples["AnnotationPage"])
        annotation = deepcopy(self.examples["Annotation"])
        annotation["body"] = self.examples["AnnotationBody"]
        page["items"] = [annotation]
        data = json.loads(AnnotationPage(**page).json())
        self.assertEqual(data["seeAlso"], page["seeAlso"])
        self.assertEqual(data["items"][0]["seeAlso"], annotation["seeAlso"])
        self.assertEqual(data["items"][0]["body"]["seeAlso"], annotation["body"]["seeAlso"])


if __name__ == '__main__':
    unittest.main()
