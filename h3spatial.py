import sys
import time
import h3
import pandas as pd
from datetime import datetime

from duckdb.experimental.spark.sql.functions import length

from auto_simulator import AutoSimulator
from drive_simulator import DriveSimulator, get_route_coordinates, get_route_coords, load_serbian_roads

# Podesavanje
H3_RESOLUTION = 9  # 15 najpreciznije, 0 najopstije

accidents_df = None
#  h3_polje, [datumi nesreca,....]
accidents_h3_time_index = {}


def parse_datetime(dt_str):

    f = '%d.%m.%Y,%H:%M'
    try:
         return datetime.strptime(str(dt_str).strip(), f)
    except Exception:
          return None


def load_accidents_data():
    global accidents_df, accidents_h3_time_index

    file_path = "./dataset/nez-opendata-2020-20210125.xlsx"
    try:
        accidents_df = pd.read_excel(file_path)
        print(f"Ucitan fajl: {file_path}")
    except Exception:
        print("Fajl nije ucitan")
        return

    print("Generisanje H3 prostorno-vremenskog indeksa...")
    generate_h3_indexes(accidents_df)


def generate_h3_indexes(accidents_df):
    for  _,row in accidents_df.iterrows():
        try:
            latituda= float(row.iloc[5])  # 5 je sa latitudom
            longituda = float(row.iloc[4])  #4 sa longitudom
            dat = parse_datetime(row.iloc[3])  # sa datumom i vremenom

            h3_cell = h3.latlng_to_cell(latituda, longituda, H3_RESOLUTION)
            accidents_h3_time_index.setdefault(h3_cell,[]).append(dat)
        except Exception:
            continue

    print(f"Ucitanih nezgoda: {len(accidents_df)}")
    print(f"Broj prostorno vremenskih indesksa: {len(accidents_h3_time_index)}")



def check_accident_zone(latituda, longituda, curr_time):
    global accidents_h3_time_index

    current_h3 =h3.latlng_to_cell(latituda, longituda, H3_RESOLUTION)
    ring=h3.grid_disk(current_h3, 2)

    all_times = []
    for cell in ring:
        all_times.extend(accidents_h3_time_index.get(cell, []))

    total = len(all_times)

    in_30Days_arr = []
    for t in all_times:
        if abs((curr_time - t).days) <= 30:
            in_30Days_arr.append(t)
    last_30days = len(in_30Days_arr)

    in_oneHour_arr =[]
    for t in all_times:
        razl =abs((curr_time - t).total_seconds()) / 3600.0 #//(mora float)
        if razl<= 1:
            in_oneHour_arr.append(t)
    last_hour=len(in_oneHour_arr)

    dangerStr=get_dangerLvl(total)

    colours = {
        "UMERENO OPASNA DEONICA": "\033[93m",
        "OPASNA DEONICA": "\033[91m",
        "VEOMA OPASNA DEONICA!": "\033[95m"
    }
    colour = colours.get(dangerStr, "\033[0m")
    reset = "\033[0m"

    print(f"{colour}{dangerStr} na ({latituda:.5f}, {longituda:.5f}){reset}")
    print(f"   Ukupno: {total}, U okviru od 1h: {last_hour}, U okviru od 30 dana: {last_30days}\n")


#po zelji ....
def get_dangerLvl(total):
    if total >= 30:
        return "VEOMA OPASNA DEONICA!"
    elif total >= 15:
        return "OPASNA DEONICA"
    elif total >=5:
        return "UMERENO OPASNA DEONICA"
    else :
        return "nema opasnosti"


# def get_nCoords_Ahead(latituda, longituda,route_coords, n_unapred):
#     closest_idx=-1
#     min_dist=sys.float_info.max
#     for i, (lat, lon) in enumerate(route_coords):
#         dist=((lat - latituda)**2 + (lon - longituda)**2)**0.5
#         if dist < min_dist:
#             min_dist=dist
#             closest_idx=i
#
#     next_coords=route_coords[closest_idx+1: closest_idx+n_unapred]
#     if len(next_coords)==0:
#         return []
#     return next_coords
# #
# def check_accidents_NPoints(latituda,longituda,n_unapred,route_coords, curr_time):
#     coords=get_nCoords_Ahead(latituda,longituda,route_coords,2)
#     hourCounter =0
#     monthCounter =0
#     allCounter=0
#     if len(coords)==0:
#         print("nema tacaka ispred automobila")
#         return None
#
#     print(coords)
#     n=len(coords)
#     for i in range(n-1):
#         point=coords[i]
#         a,b,c=check_accident_zone(point[0], point[1], curr_time,allCounter, monthCounter, hourCounter) #
#         allCounter+=a
#         monthCounter+=b
#         hourCounter+=c
#
#     print(f"{get_dangerLvl(allCounter)} ukupno: {allCounter} | u 30 dana: {monthCounter} | u 1h: {hourCounter}")
#
#     return None



if __name__ == "__main__":
    load_accidents_data()

    start_city = "Vrnjačka Banja"
    end_city = "Trstenik"

    choosenTime=datetime.strptime("08.06.2020,18:00", "%d.%m.%Y,%H:%M") #stavio sam 2020 jer ucitavam taj file
    G = load_serbian_roads()
    print(f"Ucitana mreza puteva Srbije ({len(G.nodes)} čvorova, {len(G.edges)} ivica)")

    orig, dest = get_route_coordinates(start_city, end_city)
    route_coords, route = get_route_coords(G, orig, dest)

   ## print("Route:")
  #  print(route)
   ## print("------------------------------------------\n route_coords:")
   # print(route_coords)
    drive_simulator = DriveSimulator(G, edge_color='lightgray', edge_linewidth=0.5)
    drive_simulator.prikazi_mapu(route_coords, route_color='blue', auto_marker_color='ro', auto_marker_size=8)

    automobil = AutoSimulator(route_coords, speed_kmh=250, interval=1.0)
    automobil.running = True

    print("\n=== Simulacija pokrenuta ===")
    print(route_coords)

    trenutniCvor=-10000000,-1000000
    sledeciCvor=1000000,100000000
    step = 0
    try:
        while automobil.running:
            latituda, longituda = automobil.move()
            automobil.position = latituda, longituda
            #print(f"== Položaj automobila: ({latituda:.5f}, {longituda:.5f})")
            drive_simulator.move_auto_marker(latituda, longituda, automobil.get_progress_info(), plot_pause=0.01)
            step=step+1


            if step % 7 == 0:
               check_accident_zone(latituda, longituda, choosenTime)


            if automobil.is_finished():
                print("\n=== Automobil je stigao na destinaciju! ===")
                drive_simulator.running = False
                break

            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\nSimulacija prekinuta.")
    drive_simulator.finish_drive()
