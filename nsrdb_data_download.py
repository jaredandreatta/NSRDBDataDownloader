import time
import requests
import urllib.parse
import zipfile
from io import BytesIO
import os

start = time.time()

API_KEY = "a8fySXggUoLBvVX4Vs6ZEklZJeV77sIp5YHAhwy1"
EMAIL = "spam.email.jar@gmail.com"  
BASE_URL = "https://developer.nrel.gov/api/nsrdb/v2/solar/nsrdb-GOES-aggregated-v4-0-0-download.json?"
POINTS = [
    '459719', '509306', '494903', '727916', '785338', '499138', '498108', '494903', '495932', '503145', '764015', '789539', '509276', '515509', '529125', '539639', '524927',
    '535428', '518678', '518678', '504155', '518679', '520775', '526016', '512431', '531271', '546046', '539721', '626139', '653472', '743473', '792030', '787873', '790368', 
    '713644', '550327', '554553', '538772', '523006', '514641', '576879', '570498', '571538', '588602', '651558', '645830', '566958', '553403', '698718', '711790', '535475',
    '557630', '531400', '721754', '710876', '725301', '509274', '694770', '699673', '712711', '780408', '716371', '696764', '744373', '719074'
]
FARM_ID = {
    'HOOPER_SOLAR' :  '459719' , 'TITAN_SOLAR': '509306', 'COMANCHE_SOLAR' : '494903' ,  'MARSHALL_SOLAR' : '727916', 'NORTH_STAR_SOLAR' : '785338' , 'CHAVES_SOLAR' : '499138',
    'ROSWELL_SOLAR' : '498108', 'BIGHORN_SOLAR' : '494903', 'SUN_MOUNTAIN_SOLAR' : '495932', 'THUNDERWOLF_SOLAR' : '503145', 'SHERCO_1_SOLAR' : '764015', 'LOUISE_SOLAR' : '789539',
    'CEDAR_CREEK_WIND' : '509276', 'CEDAR_CREEK_II_WIND' : '515509', 'LOGAN_WIND' : '529125', 'NORTHERN_COLORADO_WIND' : '539639', 'PEETZ_TABLE_WIND': '524927', 
    'SPRING_CANYON_WIND' : '535428', 'CEDAR_POINT_WIND' : '518678', 'GOLDEN_WEST_WIND' : '504155', 'LIMON_1_WIND' : '518679', 'LIMON_2_WIND' : '520775', 'LIMON_3_WIND' : '526016',
    'RUSH_CREEK_1_WIND' : '512431', 'RUSH_CREEK_2_WIND' : '531271', 'COLORADO_GREEN_WIND' : '546046', 'TWIN_BUTTES_WIND' : '539721', 'BORDERS_WIND' : '626139', 'COURTENAY_WIND' : '653472',
    'ODELL_WIND' : '743473', 'MOWER_COUNTY_WIND' : '792030', 'PLEASANT_VALLEY_WIND' : '787873', 'GRAND_MEADOWS_WIND' : '790368', 'PRAIRIE_ROSE_WIND' : '713644', 
    'SPINNING_SPUR_WIND' : '550327', 'WILDORADO_WIND' : '554553', 'WILDCAT_WIND' : '538772', 'ROOSEVELT_WIND' : '523006', 'SAN_JUAN_MESA_WIND' : '514641', 'LORENZO_WIND' : '576879',
    'CIRRUS_WIND' : '570498', 'HALE_WIND' : '571538', 'PALO_DURO_WIND' : '588602', 'MAMMOTH_PLAINS_WIND' : '651558', 'FOXTAIL_WIND' : '645830', 'GLEN_ULLIN_WIND' : '566958', 
    'CHEYENNE_RIDGE_1_WIND' : '553403', 'CROWNED_RIDGE_WIND' : '698718', 'BLAZING_STAR_WIND' : '711790', 'BRONCOS_PLAIN_WIND' : '535475', 'CHEYENNE_RIDGE_2_WIND' : '557630',
    'SAGAMORE_WIND' : '531400', 'FENTON_WIND' : '721754', 'MINNDAKOTA_WIND' : '710876', 'NOBLES_WIND' : '725301', 'MOUNTAIN_BREEZE_WIND' : '509274', 'DAKOTA_RANGE_3_WIND' : '694770',
    'CROWNED_RIDGE_2_WIND' : '699673', 'BLAZING_STAR_2_WIND' : '712711', 'FREEBORN_WIND' : '780408', 'LAKE_BENTON_2_WIND' : '716371', 'DAKOTA_RANGE_1_2_WIND' : '696764', 
    'HEARTLAND_DIVIDE_II_WIND' : '744373', 'NORTHERN_WIND' : '719074'
}

def main():

    for key in FARM_ID.keys():
        folder_name = f"{key}_DATA"
        os.makedirs(folder_name, exist_ok=True)
        print(f"Created folder: {folder_name}")

        
        input_data = {
        'attributes': 'air_temperature,alpha,aod,asymmetry,clearsky_dhi,clearsky_dni,clearsky_ghi,cloud_fill_flag,cloud_type,dew_point,dhi,dni,fill_flag,ghi,ozone,relative_humidity,solar_zenith_angle,ssa,surface_albedo,surface_pressure,total_precipitable_water,wind_direction,wind_speed',
        'interval': '60',
        'include_leap_day': 'true',
        'to_utc': 'false',
        'api_key': API_KEY,
        'email': EMAIL,  
    }
    # Example years; adjust as needed
    for name in [str(year) for year in range(1998, 2024)]:
        print(f"Processing name: {name}")
        for id, location_ids in enumerate(POINTS):
            input_data['names'] = [name]
            input_data['location_ids'] = location_ids
            print(f'Making request for point group {id + 1} of {len(POINTS)}...')

            headers = {'x-api-key': API_KEY}
            response = requests.post(BASE_URL, data=input_data, headers=headers)
            data = get_response_json_and_handle_errors(response)
            download_url = data['outputs']['downloadUrl']
            print(data['outputs']['message'])
            print(f"Download URL: {download_url}")

            # Polling for file readiness
            ready = False
            poll_count = 0
            while not ready and poll_count < 20:  # try up to 20 times
                csv_response = requests.get(download_url)
                # Check content-type or content length to decide if file's ready.
                if csv_response.headers.get('content-type', '').startswith('application/zip'):
                    ready = True
                    print("File is ready for download!")
                else:
                    poll_count += 1
                    print(f"File not ready yet, waiting 10 seconds... (Attempt {poll_count})")
                    time.sleep(5)

            if not ready:
                print("File still not ready after polling. Skipping this request.")
                continue

            # Now, extract the CSV from the zip file
            try:
                with zipfile.ZipFile(BytesIO(csv_response.content)) as z:
                    csv_files = [f for f in z.namelist() if f.endswith('.csv')]
                    if csv_files:
                        for idx, csv_file in enumerate(csv_files):
                            # If more than one CSV, append index to the filename.
                            if len(csv_files) > 1:
                                output_filename = f"data_{name}_{location_ids}_{idx}.csv"
                            else:
                                output_filename = f"data_{name}_{location_ids}.csv"
                            z.extract(csv_file, path="temp_extracted")
                            # Find the corresponding key for the location_id
                            for farm_name, farm_id in FARM_ID.items():
                                if farm_id == location_ids:
                                    folder_name = f"{farm_name}_DATA"
                                    break
                            os.rename(os.path.join("temp_extracted", csv_file), os.path.join(folder_name, output_filename))
                            print(f"Extracted and saved CSV file as {os.path.join(folder_name, output_filename)}")
                    else:
                        print("No CSV file found in the ZIP archive.")
            except Exception as e:
                print(f"Error processing ZIP file: {e}")

            # Delay to avoid rate limiting
            time.sleep(2)
            print('Processed')


def get_response_json_and_handle_errors(response: requests.Response) -> dict:
    """Handles response errors and returns JSON."""
    if response.status_code != 200:
        print(f"Error: {response.status_code} {response.reason}")
        print(f"Response body: {response.text}")
        exit(1)

    try:
        response_json = response.json()
    except Exception:
        print(f"Failed to parse JSON: {response.text}")
        exit(1)

    if response_json.get('errors') and len(response_json['errors']) > 0:
        errors = '\n'.join(response_json['errors'])
        print(f"API Errors: {errors}")
        exit(1)
    return response_json

if __name__ == "__main__":
    main()

    end = time.time()
    elapsed = (end - start)/60
    print(f"Elapsed time: {elapsed} Minutes")