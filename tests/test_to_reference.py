import unittest

from iiif_prezi3 import (AnnotationCollection, AnnotationPage, Canvas,
                         Collection, Manifest, Range)


class ToReferenceTest(unittest.TestCase):

    def test_to_reference(self):
        for cls in (AnnotationPage, Canvas, Collection, Manifest, Range):
            with self.subTest(cls=cls.__name__):
                resource = cls(id="https://example.org/iiif/1", label="Example")

                reference = resource.to_reference()

                self.assertEqual(reference.id, resource.id)
                self.assertEqual(reference.type, cls.__name__)

    def test_annotation_collection_has_no_to_reference(self):
        # An AnnotationCollection can't be turned into a Reference
        self.assertFalse(hasattr(AnnotationCollection, "to_reference"))


if __name__ == '__main__':
    unittest.main()
