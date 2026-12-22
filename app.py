import streamlit as st
import geopandas as gpd
import os
import zipfile
import tempfile
import matplotlib.pyplot as plt
st.title("GIS Spatial Analysis")

airports_file = st.file_uploader(
    "Upload a zipped shapefile of airports", type=["zip"], key="airports"

)
roads_file = st.file_uploader(
    "Upload Roads Shapefile",
    type=["zip"],
    key="roads"
)

countries_file = st.file_uploader(
    "Upload Countries Shapefile",
    type=["zip"],
    key="countries"
)

def read_shapefile_zip(uploaded_file):

    with tempfile.TemporaryDirectory() as temp_dir:

        zip_path = os.path.join(temp_dir, "data.zip")

        with open(zip_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall(temp_dir)

        shp_file = None

        for root, dirs, files in os.walk(temp_dir):

            for file in files:

                if file.lower().endswith(".shp"):

                    shp_file = os.path.join(root, file)
                    break

        if shp_file is None:
            return None

        return gpd.read_file(shp_file)


if st.button("Run Analysis"):
    if (
        airports_file is None
        or roads_file is None
        or countries_file is None
    ):
        st.warning("Please upload all required files.")
        st.stop()

    airports = read_shapefile_zip(airports_file)
    roads = read_shapefile_zip(roads_file)
    countries = read_shapefile_zip(countries_file)
    st.subheader("Uploaded Data")

    st.write("Airports:")
    st.dataframe(airports.head())

    st.write("Roads:")
    st.dataframe(roads.head())

    st.write("Countries:")
    st.dataframe(countries.head())


    airports.rename(columns={'name':'NAME'},inplace=True)
    airports_1=gpd.sjoin(airports,countries[['NAME','geometry']],how='inner',predicate='intersects',lsuffix='airports', rsuffix='countries')
    roads_1=gpd.sjoin(roads,countries[['NAME','geometry']],how='left',predicate='within')
    airports_2=airports_1.set_index('NAME_countries').join(countries[['NAME','POP_EST']].set_index('NAME'),how='left')
    airports_2.reset_index(inplace=True)
    airports_2.rename(
        columns={'index':'NAME_countries'},
        inplace=True
    )

    st.subheader("Airports Analysis")
    st.dataframe(airports_2)

    st.subheader("Roads Analysis")
    st.dataframe(roads_1)

    st.subheader("Countries")
    st.dataframe(countries)
    st.subheader("Airports Map")
    fig, ax = plt.subplots()

    countries.plot(ax=ax)
    airports_2.plot(ax=ax)

    st.pyplot(fig)
st.write("Streamlit is working!")