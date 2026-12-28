from ..loader import monkeypatch_schema
from ..skeleton import (Annotation, AnnotationPage, AnnotationPageRef, Canvas,
                        Collection, Id, Manifest, Range)


class AnnotationHelpers:

    def add_annotation(self, annotation, anno_page_id=None):
        """Adds the annotation object to the (AnnotationPage object in the) annotations property.

        Uses the first page when no ID is given, or creates a page if no match exists.
        External page references cannot be edited in place.

        Args:
            annotation (Annotation): the Annotation to add
            anno_page_id (str): An HTTP URL for the annotation page to which the annotation will be attached.

        Returns:
            annotation (Annotation): the Annotation attached to the AnnotationPage.

        """
        pages = self.annotations or []
        page_id = str(Id(anno_page_id).root) if anno_page_id is not None else None
        for page in pages:
            if isinstance(page, AnnotationPageRef):
                ref = page.root
                if page_id is None or getattr(ref, 'id', ref) == page_id:
                    raise ValueError("Cannot add an annotation to an external annotation page reference.")
            elif page_id is None or page.id == page_id:
                page.items.append(annotation)
                return annotation

        self.annotations = [*pages, AnnotationPage(id=anno_page_id, items=[annotation])]
        return annotation

    def make_annotation(self, anno_page_id=None, **kwargs):
        """Creates an annotation object and adds it to the annotations property using .add_annotation().

        Args:
            anno_page_id (str): An HTTP URL for the annotation page to which the annotation will be attached.
            **kwargs (): see Annotation.
        """
        annotation = Annotation(**kwargs)
        self.add_annotation(annotation, anno_page_id=anno_page_id)
        return annotation


monkeypatch_schema([Collection, Manifest, Canvas, Range], AnnotationHelpers)
