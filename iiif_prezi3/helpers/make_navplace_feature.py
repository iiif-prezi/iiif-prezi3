from ..loader import monkeypatch_schema
from ..skeleton import (AccompanyingCanvas, Canvas, Collection, GeoJSONFeature,
                        Manifest, NavPlace, PlaceholderCanvas)


class MakeNavPlaceFeature:
    def make_feature(self, id=None, label=None, geometry=None, properties=None) -> GeoJSONFeature:
        """Build a GeoJSONFeature and append it to this NavPlace's features.

        Args:
            id (str, optional): The Feature id.
            label (dict, optional): A label dict to merge into properties.
            geometry (dict): A GeoJSON geometry dict. Required by the schema.
            properties (dict, optional): Additional properties for the Feature.

        Returns:
            GeoJSONFeature: The newly-created Feature.
        """
        feature_args = {"type": "Feature"}
        if id is not None:
            feature_args["id"] = id

        merged_properties = dict(properties) if properties else {}
        if label is not None:
            merged_properties["label"] = label
        if merged_properties:
            feature_args["properties"] = merged_properties

        if geometry is not None:
            feature_args["geometry"] = geometry

        feature = GeoJSONFeature(**feature_args)

        if self.features is None:
            self.features = []
        self.features.append(feature)
        return feature


class AddNavPlaceFeature:
    def add_navplace_feature(self, id=None, label=None, geometry=None,
                             properties=None, feature_collection_id=None) -> GeoJSONFeature:
        """Create a NavPlace (if needed) and add a GeoJSON Feature to it.

        Args:
            id (str, optional): The Feature id.
            label (dict, optional): A label dict to merge into properties.
            geometry (dict): A GeoJSON geometry dict. Required by the schema.
            properties (dict, optional): Additional properties for the Feature.
            feature_collection_id (str, optional): The id for the NavPlace FeatureCollection.

        Returns:
            GeoJSONFeature: The newly-created Feature.
        """
        nav_place = self.navPlace
        if nav_place is None:
            nav_place = NavPlace(id=feature_collection_id)

        feature = nav_place.make_feature(id=id, label=label, geometry=geometry,
                                         properties=properties)
        # Only set this once the Feature is known to be valid
        self.navPlace = nav_place
        return feature


monkeypatch_schema(NavPlace, MakeNavPlaceFeature)
monkeypatch_schema(
    [Collection, Manifest, Canvas, AccompanyingCanvas, PlaceholderCanvas],
    AddNavPlaceFeature
)
