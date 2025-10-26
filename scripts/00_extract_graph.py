# scripts/00_extract_graph.py
import os
import osmnx as ox

PLACE = "El Jadida, Morocco"
OUT_DIR = "data/processed"
os.makedirs(OUT_DIR, exist_ok=True)

print("Loading graph from OSM for:", PLACE)
G = ox.graph_from_place(PLACE, network_type="drive", simplify=True)
print("Nodes:", len(G.nodes), "Edges:", len(G.edges))

gdf_nodes, gdf_edges = ox.graph_to_gdfs(G)
gdf_edges = gdf_edges.reset_index()

out_geojson = os.path.join(OUT_DIR, "roads.geojson")
print("Saving roads geojson to:", out_geojson)
gdf_edges.to_file(out_geojson, driver="GeoJSON")

graphml_file = os.path.join(OUT_DIR, "graph.graphml")
ox.save_graphml(G, graphml_file)
print("Saved graph:", graphml_file)
