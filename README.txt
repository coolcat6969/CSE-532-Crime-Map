CRIME MAP PROJECT
=================
By: Robert Lovett, Audrey Lundy, Aiden Reineke​​

This project processes crime data, geocodes addresses, and builds an
interactive Leaflet-based crime map with filters for offense type,
ZIP code, date range, heatmap and marker display.


-----------------------------------------
1. REQUIRED FILES
-----------------------------------------

You should have the following files in the project folder:

- geocode_blocks.py
- build_crime_map.py
- index.html
- crime_data.csv   (or whatever your starting CSV is)

If you already have the file:

  crime_data_geocoded.csv

in the folder, AND it contains valid latitude and longitude columns,
you do NOT need to run geocoding again.


-----------------------------------------
2. REQUIREMENTS / INSTALLATION
-----------------------------------------

Run in PowerShell or Command Prompt:

    pip install pandas requests

No other libraries are required unless you modify the scripts.


-----------------------------------------
3. GENERATING GEOCODED DATA (only if needed)
-----------------------------------------

If your raw data does not yet contain latitude and longitude columns,
run:

    python geocode_blocks.py

This will read your raw CSV, geocode the address field, and output:

    crime_data_geocoded.csv

SKIP THIS STEP if you already have a working
crime_data_geocoded.csv file.


-----------------------------------------
4. BUILDING THE WEB DATA FILES
-----------------------------------------

Once you have crime_data_geocoded.csv, run:

    python build_crime_map.py

This creates the files used by the map:

    points.json
    filter_options.json


-----------------------------------------
5. RUNNING THE MAP LOCALLY
-----------------------------------------

You cannot double-click index.html because browsers will block
local JSON loading for security reasons (CORS).

Instead, run a local web server:

PowerShell run:

    python -m http.server

Then open your browser and go to:

    http://localhost:8000


-----------------------------------------
6. USING THE MAP
-----------------------------------------

On the left dashboard you can:

- Filter by offense type
- Filter by ZIP code
- Select date ranges
- Enable or disable heatmap or markers
- Adjust heatmap radius and opacity

The results counter updates based on filters.


-----------------------------------------
7. REGENERATING DATA LATER
-----------------------------------------

If you add new crime rows or want to update geocoding:

1. Run:

       python geocode_blocks.py

   (only if new data needs geocoding)

2. Then run:

       python build_crime_map.py

Any changes will appear after refreshing the map.


-----------------------------------------
8. TROUBLESHOOTING
-----------------------------------------

• "Permission Denied" when saving CSV  
  - Close Excel or any program using the CSV.

• "CORS blocked" when loading map  
  - Use `python -m http.server`, do not open index.html directly.

• No markers or filtering  
  - Ensure points.json and filter_options.json exist and contain data.

