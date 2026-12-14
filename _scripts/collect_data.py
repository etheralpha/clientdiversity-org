import requests
import re
import os
import math
import time
import json
import copy
import pprint
from datetime import datetime, timezone
from collections import defaultdict


current_time = round(time.time()) # seconds
override_before_epoch = current_time < 1708115400
date = datetime.now(timezone.utc).strftime('%Y-%m-%d') # yyyy-mm-dd
day = time.strftime('%A', time.localtime(current_time)) # Sunday
print(f"Epoch: {current_time}")
print(f"Date: {date}")
print(f"Day: {day}")

pp = pprint.PrettyPrinter(indent=4)
use_test_data = False
print_fetch_data = False
print_processed_data = True
pretty_print = True
exit_on_fetch_error = False
exit_on_save_error = True
exit_on_report_error = False

migalabs_token = os.environ.get("MIGALABS_TOKEN")
google_form_error_report_url = os.environ.get("ERROR_REPORT_ENDPOINT")

# enter values for local testing
# migalabs_token = ""
# google_form_error_report_url = ""

main_cl_clinets = ["lighthouse", "nimbus", "teku", "prysm", "lodestar", "hermes", "silver", "caplin", "erigon", "grandine"]


def fetch(url, method="GET", payload={}, headers={}, retries=2, data_type="json"):
  print(f"Fetch: {url}")
  response = {"status": 0, "attempts": 0, "data": None}
  try: 
    while response["attempts"] <= retries and (response["status"] != 200 or response["data"] == None):
      rate_limited_domains = ["rated.network"]
      rate_limited = any(domain in url for domain in rate_limited_domains)
      if (rate_limited or response["attempts"] > 0):
        time.sleep(1.05)
      response["attempts"] = response["attempts"] + 1
      r = requests.request(method, url, headers=headers, data=payload, timeout=30)
      r.raise_for_status()
      if data_type == "json":
        response = {"status": r.status_code, "attempts": response["attempts"], "data": r.json()}
      elif data_type == "text":
        response = {"status": r.status_code, "attempts": response["attempts"], "data": r.text}
      else:
        response = {"status": r.status_code, "attempts": response["attempts"], "data": r.content}
  except Exception as e:
    error = f"Fetch failed: {url}\nResponse:{r.text}\nError: {e}"
    report_error(error)
    if exit_on_fetch_error:
      raise SystemExit(error)
    else:
      print(error)
  finally:
    print_data("fetch", response, label=None)
    return response

def save_to_file(rel_path, data):
  if not rel_path.startswith("/"):
    rel_path = "/" + rel_path
  abs_path = os.path.dirname(__file__) + rel_path
  # skip file save if using test data
  if use_test_data:
    return
  else:
    todays_data =  {
      "date":date,
      "timestamp":current_time,
      "data":data
    }
    # check if file exists yet
    if os.path.isfile(abs_path):
      try:
        with open(abs_path, 'r') as f:
          all_data = json.load(f)
          # check if there's already data for today
          if date != all_data[-1]['date'] and all_data[-1]['data'] != None:
            # append todays data to historical data and write to file
            all_data.append(todays_data)
            with open(abs_path, 'w') as f:
              json.dump(all_data, f, indent=None, separators=(',', ':'))
            f.close()
            print(f"{rel_path} data has been updated")
          # if the data was null or override set then overwrite last entry
          elif date == all_data[-1]['date'] and (all_data[-1]['data'] == None or override_before_epoch):
            del all_data[-1]
            # append todays data to historical data and write to file
            all_data.append(todays_data)
            with open(abs_path, 'w') as f:
              json.dump(all_data, f, indent=None, separators=(',', ':'))
            f.close()
            print(f"{rel_path} data has been updated")
          else:
            print(f"{rel_path} data for the current date was already recorded")
      except:
        # file is empty or malformed data
        error = f"ERROR: {rel_path} file read error"
        report_error(error)
        if exit_on_save_error:
          raise SystemExit(error)
        else:
          print(error)
    else:
      # create new file with today's data
      all_data = []
      all_data.append(todays_data)
      with open(abs_path, 'w') as f:
        json.dump(all_data, f, indent=None, separators=(',', ':'))
      f.close()
      print(f"{rel_path} data has been updated")

def report_error(error, context=""):
  if use_test_data:
    return
  else:
    data = {
      # "entry.2112281434": "name",    # text
      # "entry.1600556346": "option3", # dropdown
      # "entry.819260047": ["option2", "option3"], #checkbox multiple
      # "entry.1682233942": "option5"  # checkbox single
      "entry.76518486": error,
      "entry.943255668": context
    }
    try:
      requests.post(google_form_error_report_url, data)
      print("Error submitted")
    except:
      error = f"ERROR: {path} file read error"
      if exit_on_report_error:
        raise SystemExit(error)
      else:
        print(error)


def print_file(rel_path):
  # add leading / to relative path if not present
  if not rel_path.startswith("/"):
    rel_path = "/" + rel_path
  abs_path = os.path.dirname(__file__) + rel_path
  if os.path.isfile(abs_path):
    with open(abs_path, 'r') as f:
      contents = json.load(f)
      if pretty_print:
        pprint(contents)
      else:
        print(contents)
  else:
    print("not file")

def print_data(context, data, label=None):
  if context == "fetch" and print_fetch_data:
    if label:
      print(f"{label}:")
    if pretty_print:
      pp.pprint(data)
    else:
      print(data)
  if context == "processed" and print_processed_data:
    if label:
      print(f"{label}:")
    if pretty_print:
      pp.pprint(data)
    else:
      print(data)

def pprint(data):
  pp.pprint(data)



########################################
# MIGALABS
########################################


def get_migalabs_marketshare_data():
  if use_test_data:
    response = {'status': 200, 'attempts': 1, 'data': [{"timestamp":"2023-10-03T04:37:09Z","data":[{"client_name":"lighthouse","node_count":2867},{"client_name":"prysm","node_count":2206},{"client_name":"teku","node_count":1303},{"client_name":"nimbus","node_count":836},{"client_name":"lodestar","node_count":252},{"client_name":"grandine","node_count":213},{"client_name":"unknown","node_count":28}]}]}
    print_data("fetch", response)
    return response
  else:
    url = "https://www.migalabs.io/api/eth/v1/nodes/consensus/all/client_diversity"
    payload = {}
    headers = {
      'X-Api-Key': migalabs_token
    }
    response = fetch(url, "GET", payload, headers)
    return response

def process_migalabs_marketshare_data(raw_data):
  # example migalabs raw data:
    # raw_data = {'status': 200, 'attempts': 1, 'data': [{
    #   "timestamp": "2023-10-03T04:37:09Z",
    #   "data": [
    #     {
    #       "client_name": "lighthouse",
    #       "node_count": 2867
    #     },
    #     {
    #       "client_name": "prysm",
    #       "node_count": 2206
    #     },
    #     {
    #       "client_name": "teku",
    #       "node_count": 1303
    #     },
    #     {
    #       "client_name": "nimbus",
    #       "node_count": 836
    #     },
    #     {
    #       "client_name": "lodestar",
    #       "node_count": 252
    #     },
    #     {
    #       "client_name": "grandine",
    #       "node_count": 213
    #     },
    #     {
    #       "client_name": "unknown",
    #       "node_count": 28
    #     }
    #   ]
    # }]}

  threshold_percentage = 0.5 # represented as a percent, not a decimal
  sample_size = 0
  reformatted_data = []
  filtered_data = [{"name": "other", "value": 0}]
  marketshare_data = []
  extra_data = {}
  final_data = {}

  # reformat data into a list of dicts
  for item in raw_data["data"][0]["data"]:
    reformatted_data.append({"name": item["client_name"].lower(), "value": item["node_count"]})
    sample_size += item["node_count"]
  # pprint(["reformatted_data", reformatted_data])
  # pprint(["sample_size", sample_size])

  # filter out items either under the threshold and not in the main_cl_clinets list
  for item in reformatted_data:
    if item["name"] in main_cl_clinets:
      filtered_data.append({"name": item["name"], "value": item["value"]})
    elif (item["value"] / sample_size * 100) >= threshold_percentage:
      filtered_data.append({"name": item["name"], "value": item["value"]})
    else:
      filtered_data[0]["value"] += item["value"]
  # pprint(["filtered_data", filtered_data])

  # calculate the marketshare for each client
  for item in filtered_data:
    marketshare = item["value"] / sample_size
    marketshare_data.append({"name": item["name"], "value": marketshare})
  # pprint(["marketshare_data", marketshare_data])

  # sort the list by marketshare descending
  sorted_data = sorted(marketshare_data, key=lambda k : k['value'], reverse=True)
  # pprint(["sorted_data", sorted_data])

  # supplemental data
  extra_data["data_source"] = "migalabs"
  extra_data["has_majority"] = False
  extra_data["has_supermajority"] = False
  extra_data["danger_client"] = ""
  if sorted_data[0]["value"] >= .50:
    extra_data["has_majority"] = True
    extra_data["danger_client"] = sorted_data[0]["name"]
  if sorted_data[0]["value"] >= .66:
    extra_data["has_supermajority"] = True
  extra_data["top_client"] = sorted_data[0]["name"]
  # pprint(["extra_data", extra_data])

  # create final data dict
  final_data["distribution"] = sorted_data
  final_data["other"] = extra_data
  print_data("processed", final_data, "final_data_migalabs")

  return final_data

def migalabs_marketshare():
  raw_data = get_migalabs_marketshare_data()
  save_to_file("../_data/raw/migalabs_raw.json", raw_data["data"])
  processed_data = process_migalabs_marketshare_data(raw_data)
  save_to_file("../_data/migalabs.json", processed_data)


########################################
# PROBELAB
########################################

def get_probelab_marketshare_data():
  if use_test_data:
    response = {'status': 200, 'attempts': 1, 'data': [{'dimension': 'Lighthouse', 'value': 4211.384615384615, 'pct': 51.000484405857584}, {'dimension': 'Prysm', 'value': 1700.8461538461538, 'pct': 20.597495994336178}, {'dimension': 'Nimbus', 'value': 801.0769230769231, 'pct': 9.701158847859299}, {'dimension': 'Teku', 'value': 624.3846153846154, 'pct': 7.561389126951597}, {'dimension': 'Hermes', 'value': 215.0, 'pct': 2.6036814845176437}, {'dimension': 'Lodestar', 'value': 209.07692307692307, 'pct': 2.5319521556060662}, {'dimension': 'Other', 'value': 351.15384615384613, 'pct': 4.252524499757797}, {'dimension': 'Unknown', 'value': 144.6153846153846, 'pct': 1.7513134851138354}]}
    print_data("fetch", response)
    return response
  else:
    url = 'https://ethpandaops.io/ethereum/mainnet/charts/agent-types-avg/fullscreen/?chart_type=pie&max_agents=6'
    payload = {}
    headers = {
      'HX-Request': 'true'
    }
    response = fetch(url, "GET", payload, headers, data_type="text")
    response['data'] = re.search(
      r'"dataset"\s*:\s*\{\s*'
      r'"dimensions"\s*:\s*\[[^\]]*\]\s*,\s*'
      r'"source"\s*:\s*(\[[^\]]*\])',
      response['data']
    )
    response['data'] = json.loads(response['data'].group(1))
    return response

def process_probelab_marketshare_data(raw_data):
  # example probelab raw data:
    # raw_data = {'status': 200, 'attempts': 1, 'data': [
    #   {
    #     'dimension': 'Lighthouse', 
    #     'value': 4211.384615384615, 
    #     'pct': 51.000484405857584
    #   },
    #   {
    #     'dimension': 'Prysm', 
    #     'value': 1700.8461538461538, 
    #     'pct': 20.597495994336178
    #   },
    #   {
    #     'dimension': 'Nimbus', 
    #     'value': 801.0769230769231, 
    #     'pct': 9.701158847859299
    #   },
    #   {
    #     'dimension': 'Teku', 
    #     'value': 624.3846153846154, 
    #     'pct': 7.561389126951597
    #   },
    #   {
    #     'dimension': 'Hermes', 
    #     'value': 215.0, 
    #     'pct': 2.6036814845176437
    #   },
    #   {
    #     'dimension': 'Lodestar', 
    #     'value': 209.07692307692307, 
    #     'pct': 2.5319521556060662
    #   },
    #   {
    #     'dimension': 'Other', 
    #     'value': 351.15384615384613, 
    #     'pct': 4.252524499757797
    #   },
    #   {
    #     'dimension': 'Unknown', 
    #     'value': 144.6153846153846, 
    #     'pct': 1.7513134851138354
    #   }
    # ]}

  reformatted_data = []
  extra_data = {}
  final_data = {}

  # reformat data into a list of dicts
  for item in raw_data["data"]:
    reformatted_data.append({"name": item["dimension"].lower(), "value": item["pct"]/100})
  # pprint(["reformatted_data", reformatted_data])

  # sort the list by marketshare descending
  sorted_data = sorted(reformatted_data, key=lambda k : k['value'], reverse=True)
  # pprint(["sorted_data", sorted_data])

  # supplemental data
  extra_data["data_source"] = "probelab"
  extra_data["has_majority"] = False
  extra_data["has_supermajority"] = False
  extra_data["danger_client"] = ""
  if sorted_data[0]["value"] >= .50:
    extra_data["has_majority"] = True
    extra_data["danger_client"] = sorted_data[0]["name"]
  if sorted_data[0]["value"] >= .66:
    extra_data["has_supermajority"] = True
  extra_data["top_client"] = sorted_data[0]["name"]
  # pprint(["extra_data", extra_data])

  # create final data dict
  final_data["distribution"] = sorted_data
  final_data["other"] = extra_data
  print_data("processed", final_data, "final_data_probelab")

  return final_data

def probelab_marketshare():
  raw_data = get_probelab_marketshare_data()
  save_to_file("../_data/raw/probelab_raw.json", raw_data["data"])
  processed_data = process_probelab_marketshare_data(raw_data)
  save_to_file("../_data/probelab.json", processed_data)


########################################
# ETHPANDAOPS
########################################

def get_ethpandaops_marketshare_data():
  if use_test_data:
    response = {'status': 200, 'attempts': 1, 'data': [{'avg_blob_count': 8, 'avg_gas_used': 19677026, 'avg_mev_value_eth': 0.009640095550329207, 'blob_count': 16, 'block_count': 2, 'block_first_seen_p50_ms': 2095.5, 'block_first_seen_p90_ms': 2604.7000000000003, 'client': 'caplin', 'day_start_date': '2026-12-07', 'layer': 'consensus', 'mev_block_count': 2, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1796693214}, {'avg_blob_count': 7.428571428571429, 'avg_gas_used': 25245912.14285714, 'avg_mev_value_eth': 0.010870900444174676, 'blob_count': 52, 'block_count': 7, 'block_first_seen_p50_ms': 1432, 'block_first_seen_p90_ms': 2301.2000000000007, 'client': 'grandine', 'day_start_date': '2026-12-07', 'layer': 'consensus', 'mev_block_count': 4, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1796693214}, {'avg_blob_count': 5.4338235294117645, 'avg_gas_used': 29583261.222163867, 'avg_mev_value_eth': 0.05504476306856453, 'blob_count': 10346, 'block_count': 1904, 'block_first_seen_p50_ms': 1523.5, 'block_first_seen_p90_ms': 3083.1000000000004, 'client': 'lighthouse', 'day_start_date': '2026-12-07', 'layer': 'consensus', 'mev_block_count': 1737, 'missed_slot_count': 2, 'orphaned_block_count': 4, 'updated_date_time': 1796693214}, {'avg_blob_count': 5.717054263565892, 'avg_gas_used': 29865314.643410854, 'avg_mev_value_eth': 0.022491229852423175, 'blob_count': 1475, 'block_count': 258, 'block_first_seen_p50_ms': 1589.25, 'block_first_seen_p90_ms': 1882, 'client': 'lodestar', 'day_start_date': '2026-12-07', 'layer': 'consensus', 'mev_block_count': 241, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1796693214}, {'avg_blob_count': 5.382857142857143, 'avg_gas_used': 28911435.08, 'avg_mev_value_eth': 0.06940785692807655, 'blob_count': 1884, 'block_count': 350, 'block_first_seen_p50_ms': 2110, 'block_first_seen_p90_ms': 2424.8, 'client': 'nimbus', 'day_start_date': '2026-12-07', 'layer': 'consensus', 'mev_block_count': 312, 'missed_slot_count': 1, 'orphaned_block_count': 0, 'updated_date_time': 1796693214}, {'avg_blob_count': 5.4051282051282055, 'avg_gas_used': 30088387.70820513, 'avg_mev_value_eth': 0.038280947957208634, 'blob_count': 10540, 'block_count': 1950, 'block_first_seen_p50_ms': 1702.75, 'block_first_seen_p90_ms': 3024.0500000000015, 'client': 'prysm', 'day_start_date': '2026-12-07', 'layer': 'consensus', 'mev_block_count': 1773, 'missed_slot_count': 0, 'orphaned_block_count': 1, 'updated_date_time': 1796693214}, {'avg_blob_count': 5.567164179104478, 'avg_gas_used': 31456852.106965173, 'avg_mev_value_eth': 0.025372455900863965, 'blob_count': 4476, 'block_count': 804, 'block_first_seen_p50_ms': 1517.75, 'block_first_seen_p90_ms': 3116.85, 'client': 'teku', 'day_start_date': '2026-12-07', 'layer': 'consensus', 'mev_block_count': 775, 'missed_slot_count': 1, 'orphaned_block_count': 1, 'updated_date_time': 1796693214}, {'avg_blob_count': 5.767051416579224, 'avg_gas_used': 31201807.487408184, 'avg_mev_value_eth': 0.047322609957266726, 'blob_count': 10992, 'block_count': 1906, 'block_first_seen_p50_ms': 2611.5, 'block_first_seen_p90_ms': 3185, 'client': 'unknown', 'day_start_date': '2026-12-07', 'layer': 'consensus', 'mev_block_count': 1831, 'missed_slot_count': 7, 'orphaned_block_count': 2, 'updated_date_time': 1796693214}, {'avg_blob_count': 5.25, 'avg_gas_used': 33561058.75, 'avg_mev_value_eth': 0.012331807378344271, 'blob_count': 21, 'block_count': 4, 'block_first_seen_p50_ms': 1472, 'block_first_seen_p90_ms': 1538.6000000000001, 'client': 'caplin', 'day_start_date': '2026-12-08', 'layer': 'consensus', 'mev_block_count': 4, 'missed_slot_count': 1, 'orphaned_block_count': 0, 'updated_date_time': 1796776023}, {'avg_blob_count': 1.75, 'avg_gas_used': 32856947.25, 'avg_mev_value_eth': 0.014040944292546674, 'blob_count': 7, 'block_count': 4, 'block_first_seen_p50_ms': 1417, 'block_first_seen_p90_ms': 1893.1, 'client': 'grandine', 'day_start_date': '2026-12-08', 'layer': 'consensus', 'mev_block_count': 4, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1796776023}, {'avg_blob_count': 4.962552742616034, 'avg_gas_used': 29690742.989978902, 'avg_mev_value_eth': 0.017240588191100588, 'blob_count': 9409, 'block_count': 1896, 'block_first_seen_p50_ms': 1544, 'block_first_seen_p90_ms': 3189, 'client': 'lighthouse', 'day_start_date': '2026-12-08', 'layer': 'consensus', 'mev_block_count': 1755, 'missed_slot_count': 12, 'orphaned_block_count': 3, 'updated_date_time': 1796776023}, {'avg_blob_count': 4.730290456431535, 'avg_gas_used': 29751622.008298755, 'avg_mev_value_eth': 0.019660054906266513, 'blob_count': 1140, 'block_count': 241, 'block_first_seen_p50_ms': 1582, 'block_first_seen_p90_ms': 1904, 'client': 'lodestar', 'day_start_date': '2026-12-08', 'layer': 'consensus', 'mev_block_count': 218, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1796776023}, {'avg_blob_count': 5.031609195402299, 'avg_gas_used': 29289805.083333332, 'avg_mev_value_eth': 0.01704031684873214, 'blob_count': 1751, 'block_count': 348, 'block_first_seen_p50_ms': 2121.5, 'block_first_seen_p90_ms': 2434.9, 'client': 'nimbus', 'day_start_date': '2026-12-08', 'layer': 'consensus', 'mev_block_count': 317, 'missed_slot_count': 0, 'orphaned_block_count': 3, 'updated_date_time': 1796776023}, {'avg_blob_count': 4.969795037756203, 'avg_gas_used': 29331072.965480044, 'avg_mev_value_eth': 0.01791216460534546, 'blob_count': 9214, 'block_count': 1854, 'block_first_seen_p50_ms': 1691, 'block_first_seen_p90_ms': 3082.7000000000003, 'client': 'prysm', 'day_start_date': '2026-12-08', 'layer': 'consensus', 'mev_block_count': 1701, 'missed_slot_count': 13, 'orphaned_block_count': 0, 'updated_date_time': 1796776023}, {'avg_blob_count': 5.151633986928105, 'avg_gas_used': 31295462.43398693, 'avg_mev_value_eth': 0.014939731678664685, 'blob_count': 3941, 'block_count': 765, 'block_first_seen_p50_ms': 1502, 'block_first_seen_p90_ms': 3093.6000000000004, 'client': 'teku', 'day_start_date': '2026-12-08', 'layer': 'consensus', 'mev_block_count': 750, 'missed_slot_count': 2, 'orphaned_block_count': 0, 'updated_date_time': 1796776023}, {'avg_blob_count': 5.128051818634778, 'avg_gas_used': 31503212.057299454, 'avg_mev_value_eth': 0.30140962262798904, 'blob_count': 10292, 'block_count': 2007, 'block_first_seen_p50_ms': 2513, 'block_first_seen_p90_ms': 3183, 'client': 'unknown', 'day_start_date': '2026-12-08', 'layer': 'consensus', 'mev_block_count': 1943, 'missed_slot_count': 44, 'orphaned_block_count': 3, 'updated_date_time': 1796776023}, {'avg_blob_count': 9, 'avg_gas_used': 45993354, 'avg_mev_value_eth': 0.011307020725217998, 'blob_count': 9, 'block_count': 1, 'block_first_seen_p50_ms': 1473, 'block_first_seen_p90_ms': 1473, 'client': 'caplin', 'day_start_date': '2026-12-09', 'layer': 'consensus', 'mev_block_count': 1, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1796862435}, {'avg_blob_count': 6.5, 'avg_gas_used': 25721862.1875, 'avg_mev_value_eth': 0.029050510314621976, 'blob_count': 104, 'block_count': 16, 'block_first_seen_p50_ms': 1488, 'block_first_seen_p90_ms': 3494.25, 'client': 'grandine', 'day_start_date': '2026-12-09', 'layer': 'consensus', 'mev_block_count': 10, 'missed_slot_count': 0, 'orphaned_block_count': 1, 'updated_date_time': 1796862435}, {'avg_blob_count': 6.009268292682926, 'avg_gas_used': 29811761.334146343, 'avg_mev_value_eth': 0.026304481876238392, 'blob_count': 12319, 'block_count': 2050, 'block_first_seen_p50_ms': 1555.25, 'block_first_seen_p90_ms': 3208.6, 'client': 'lighthouse', 'day_start_date': '2026-12-09', 'layer': 'consensus', 'mev_block_count': 1882, 'missed_slot_count': 5, 'orphaned_block_count': 1, 'updated_date_time': 1796862435}, {'avg_blob_count': 6.235294117647059, 'avg_gas_used': 30935193.831932772, 'avg_mev_value_eth': 0.027606715163717096, 'blob_count': 1484, 'block_count': 238, 'block_first_seen_p50_ms': 1594.5, 'block_first_seen_p90_ms': 2295.9500000000003, 'client': 'lodestar', 'day_start_date': '2026-12-09', 'layer': 'consensus', 'mev_block_count': 213, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1796862435}, {'avg_blob_count': 5.71976401179941, 'avg_gas_used': 27959918.339233037, 'avg_mev_value_eth': 0.023836894304267026, 'blob_count': 1939, 'block_count': 339, 'block_first_seen_p50_ms': 2113, 'block_first_seen_p90_ms': 2465.4, 'client': 'nimbus', 'day_start_date': '2026-12-09', 'layer': 'consensus', 'mev_block_count': 298, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1796862435}, {'avg_blob_count': 6.008196721311475, 'avg_gas_used': 29811711.186338797, 'avg_mev_value_eth': 0.03597580227177929, 'blob_count': 10995, 'block_count': 1830, 'block_first_seen_p50_ms': 1695, 'block_first_seen_p90_ms': 2994.2000000000003, 'client': 'prysm', 'day_start_date': '2026-12-09', 'layer': 'consensus', 'mev_block_count': 1670, 'missed_slot_count': 12, 'orphaned_block_count': 0, 'updated_date_time': 1796862435}, {'avg_blob_count': 6.09549795361528, 'avg_gas_used': 30626034.34106412, 'avg_mev_value_eth': 0.022597084023672043, 'blob_count': 4468, 'block_count': 733, 'block_first_seen_p50_ms': 1494, 'block_first_seen_p90_ms': 3116.1000000000004, 'client': 'teku', 'day_start_date': '2026-12-09', 'layer': 'consensus', 'mev_block_count': 717, 'missed_slot_count': 4, 'orphaned_block_count': 1, 'updated_date_time': 1796862435}, {'avg_blob_count': 6.447516641065028, 'avg_gas_used': 31508747.494111624, 'avg_mev_value_eth': 0.029984107269024448, 'blob_count': 12592, 'block_count': 1953, 'block_first_seen_p50_ms': 2604, 'block_first_seen_p90_ms': 3208.6000000000004, 'client': 'unknown', 'day_start_date': '2026-12-09', 'layer': 'consensus', 'mev_block_count': 1885, 'missed_slot_count': 14, 'orphaned_block_count': 2, 'updated_date_time': 1796862435}, {'avg_blob_count': 2, 'avg_gas_used': 22244572.333333332, 'avg_mev_value_eth': 0.004877996386295437, 'blob_count': 6, 'block_count': 3, 'block_first_seen_p50_ms': 1502.5, 'block_first_seen_p90_ms': 1685.3000000000002, 'client': 'caplin', 'day_start_date': '2026-12-10', 'layer': 'consensus', 'mev_block_count': 2, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1796970447}, {'avg_blob_count': 5.333333333333333, 'avg_gas_used': 30671429.222222224, 'avg_mev_value_eth': 0.010570161537278544, 'blob_count': 48, 'block_count': 9, 'block_first_seen_p50_ms': 1514, 'block_first_seen_p90_ms': 1746.2, 'client': 'grandine', 'day_start_date': '2026-12-10', 'layer': 'consensus', 'mev_block_count': 8, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1796970447}, {'avg_blob_count': 5.417525773195877, 'avg_gas_used': 29944767.33298969, 'avg_mev_value_eth': 0.016326813215579272, 'blob_count': 10510, 'block_count': 1940, 'block_first_seen_p50_ms': 1556.75, 'block_first_seen_p90_ms': 3218, 'client': 'lighthouse', 'day_start_date': '2026-12-10', 'layer': 'consensus', 'mev_block_count': 1826, 'missed_slot_count': 2, 'orphaned_block_count': 0, 'updated_date_time': 1796970447}, {'avg_blob_count': 6.072289156626506, 'avg_gas_used': 29278008.220883533, 'avg_mev_value_eth': 0.012222540338184488, 'blob_count': 1512, 'block_count': 249, 'block_first_seen_p50_ms': 1574, 'block_first_seen_p90_ms': 1818.2000000000003, 'client': 'lodestar', 'day_start_date': '2026-12-10', 'layer': 'consensus', 'mev_block_count': 231, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1796970447}, {'avg_blob_count': 5.584795321637427, 'avg_gas_used': 29991701.90350877, 'avg_mev_value_eth': 0.019321913922186608, 'blob_count': 1910, 'block_count': 342, 'block_first_seen_p50_ms': 2111.25, 'block_first_seen_p90_ms': 2379.8, 'client': 'nimbus', 'day_start_date': '2026-12-10', 'layer': 'consensus', 'mev_block_count': 305, 'missed_slot_count': 0, 'orphaned_block_count': 2, 'updated_date_time': 1796970447}, {'avg_blob_count': 5.572038420490928, 'avg_gas_used': 29596836.580576308, 'avg_mev_value_eth': 0.019148177904052734, 'blob_count': 10442, 'block_count': 1874, 'block_first_seen_p50_ms': 1665.5, 'block_first_seen_p90_ms': 2974.500000000001, 'client': 'prysm', 'day_start_date': '2026-12-10', 'layer': 'consensus', 'mev_block_count': 1695, 'missed_slot_count': 1, 'orphaned_block_count': 2, 'updated_date_time': 1796970447}, {'avg_blob_count': 5.6880733944954125, 'avg_gas_used': 31839399.747051112, 'avg_mev_value_eth': 0.043336835500760784, 'blob_count': 4340, 'block_count': 763, 'block_first_seen_p50_ms': 1516, 'block_first_seen_p90_ms': 3114.8, 'client': 'teku', 'day_start_date': '2026-12-10', 'layer': 'consensus', 'mev_block_count': 756, 'missed_slot_count': 1, 'orphaned_block_count': 2, 'updated_date_time': 1796970447}, {'avg_blob_count': 5.9035, 'avg_gas_used': 30931093.8405, 'avg_mev_value_eth': 0.017577281177893977, 'blob_count': 11807, 'block_count': 2000, 'block_first_seen_p50_ms': 2493.5, 'block_first_seen_p90_ms': 3186.05, 'client': 'unknown', 'day_start_date': '2026-12-10', 'layer': 'consensus', 'mev_block_count': 1913, 'missed_slot_count': 5, 'orphaned_block_count': 5, 'updated_date_time': 1796970447}, {'avg_blob_count': 6, 'avg_gas_used': 39193523, 'avg_mev_value_eth': 0.006960872687220325, 'blob_count': 6, 'block_count': 1, 'block_first_seen_p50_ms': 1414, 'block_first_seen_p90_ms': 1414, 'client': 'caplin', 'day_start_date': '2026-12-11', 'layer': 'consensus', 'mev_block_count': 1, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1797035255}, {'avg_blob_count': 4.166666666666667, 'avg_gas_used': 28023469.833333332, 'avg_mev_value_eth': 0.01029793536206439, 'blob_count': 25, 'block_count': 6, 'block_first_seen_p50_ms': 1370.25, 'block_first_seen_p90_ms': 1488.25, 'client': 'grandine', 'day_start_date': '2026-12-11', 'layer': 'consensus', 'mev_block_count': 5, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1797035255}, {'avg_blob_count': 5.262702702702703, 'avg_gas_used': 30161825.56972973, 'avg_mev_value_eth': 0.013524716557457949, 'blob_count': 9736, 'block_count': 1850, 'block_first_seen_p50_ms': 1542, 'block_first_seen_p90_ms': 3183.1000000000004, 'client': 'lighthouse', 'day_start_date': '2026-12-11', 'layer': 'consensus', 'mev_block_count': 1723, 'missed_slot_count': 6, 'orphaned_block_count': 1, 'updated_date_time': 1797035255}, {'avg_blob_count': 6.048034934497816, 'avg_gas_used': 30452088.358078603, 'avg_mev_value_eth': 0.025540443946593515, 'blob_count': 1385, 'block_count': 229, 'block_first_seen_p50_ms': 1577, 'block_first_seen_p90_ms': 2016.6000000000063, 'client': 'lodestar', 'day_start_date': '2026-12-11', 'layer': 'consensus', 'mev_block_count': 220, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1797035255}, {'avg_blob_count': 5.175202156334231, 'avg_gas_used': 29412032.02425876, 'avg_mev_value_eth': 0.017295518090797605, 'blob_count': 1920, 'block_count': 371, 'block_first_seen_p50_ms': 2119, 'block_first_seen_p90_ms': 2448, 'client': 'nimbus', 'day_start_date': '2026-12-11', 'layer': 'consensus', 'mev_block_count': 337, 'missed_slot_count': 1, 'orphaned_block_count': 2, 'updated_date_time': 1797035255}, {'avg_blob_count': 5.78143550998381, 'avg_gas_used': 29852822.931462493, 'avg_mev_value_eth': 0.01404092555111223, 'blob_count': 10713, 'block_count': 1853, 'block_first_seen_p50_ms': 1696.5, 'block_first_seen_p90_ms': 3085.3999999999996, 'client': 'prysm', 'day_start_date': '2026-12-11', 'layer': 'consensus', 'mev_block_count': 1681, 'missed_slot_count': 2, 'orphaned_block_count': 3, 'updated_date_time': 1797035255}, {'avg_blob_count': 5.824146981627297, 'avg_gas_used': 30583136.148293965, 'avg_mev_value_eth': 0.014976915084024982, 'blob_count': 4438, 'block_count': 762, 'block_first_seen_p50_ms': 1480.75, 'block_first_seen_p90_ms': 3068, 'client': 'teku', 'day_start_date': '2026-12-11', 'layer': 'consensus', 'mev_block_count': 736, 'missed_slot_count': 1, 'orphaned_block_count': 0, 'updated_date_time': 1797035255}, {'avg_blob_count': 5.883166428230806, 'avg_gas_used': 31007054.452551264, 'avg_mev_value_eth': 0.01536791653695443, 'blob_count': 12337, 'block_count': 2097, 'block_first_seen_p50_ms': 2416, 'block_first_seen_p90_ms': 3186.5, 'client': 'unknown', 'day_start_date': '2026-12-11', 'layer': 'consensus', 'mev_block_count': 1988, 'missed_slot_count': 12, 'orphaned_block_count': 3, 'updated_date_time': 1797035255}, {'avg_blob_count': 2, 'avg_gas_used': 31007385.75, 'avg_mev_value_eth': 0.004253493187740365, 'blob_count': 8, 'block_count': 4, 'block_first_seen_p50_ms': 1439.5, 'block_first_seen_p90_ms': 1914.25, 'client': 'caplin', 'day_start_date': '2026-12-12', 'layer': 'consensus', 'mev_block_count': 3, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1797121668}, {'avg_blob_count': 3, 'avg_gas_used': 26285177.42857143, 'avg_mev_value_eth': 0.0036895985769199563, 'blob_count': 21, 'block_count': 7, 'block_first_seen_p50_ms': 1405, 'block_first_seen_p90_ms': 1641.3000000000002, 'client': 'grandine', 'day_start_date': '2026-12-12', 'layer': 'consensus', 'mev_block_count': 7, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1797121668}, {'avg_blob_count': 3.9961496149614963, 'avg_gas_used': 29456250.154015403, 'avg_mev_value_eth': 0.0078842886284148, 'blob_count': 7265, 'block_count': 1818, 'block_first_seen_p50_ms': 1526.25, 'block_first_seen_p90_ms': 3189.5, 'client': 'lighthouse', 'day_start_date': '2026-12-12', 'layer': 'consensus', 'mev_block_count': 1687, 'missed_slot_count': 1, 'orphaned_block_count': 1, 'updated_date_time': 1797121668}, {'avg_blob_count': 3.849557522123894, 'avg_gas_used': 32587725.088495575, 'avg_mev_value_eth': 0.012889741256503611, 'blob_count': 870, 'block_count': 226, 'block_first_seen_p50_ms': 1572.5, 'block_first_seen_p90_ms': 1745.5, 'client': 'lodestar', 'day_start_date': '2026-12-12', 'layer': 'consensus', 'mev_block_count': 218, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1797121668}, {'avg_blob_count': 4.194117647058824, 'avg_gas_used': 28670383.279411763, 'avg_mev_value_eth': 0.006597782340672343, 'blob_count': 1426, 'block_count': 340, 'block_first_seen_p50_ms': 2101, 'block_first_seen_p90_ms': 2434.15, 'client': 'nimbus', 'day_start_date': '2026-12-12', 'layer': 'consensus', 'mev_block_count': 293, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1797121668}, {'avg_blob_count': 4.206555671175859, 'avg_gas_used': 29825383.74037461, 'avg_mev_value_eth': 0.008938404322535686, 'blob_count': 8085, 'block_count': 1922, 'block_first_seen_p50_ms': 1680, 'block_first_seen_p90_ms': 3077.5, 'client': 'prysm', 'day_start_date': '2026-12-12', 'layer': 'consensus', 'mev_block_count': 1753, 'missed_slot_count': 3, 'orphaned_block_count': 0, 'updated_date_time': 1797121668}, {'avg_blob_count': 4.243774574049803, 'avg_gas_used': 31394908.86238532, 'avg_mev_value_eth': 0.006880520225994197, 'blob_count': 3238, 'block_count': 763, 'block_first_seen_p50_ms': 1494, 'block_first_seen_p90_ms': 3071.4000000000005, 'client': 'teku', 'day_start_date': '2026-12-12', 'layer': 'consensus', 'mev_block_count': 745, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1797121668}, {'avg_blob_count': 4.2929724596391265, 'avg_gas_used': 31135752.15337132, 'avg_mev_value_eth': 0.007149055630182884, 'blob_count': 9041, 'block_count': 2106, 'block_first_seen_p50_ms': 2267.5, 'block_first_seen_p90_ms': 3165.75, 'client': 'unknown', 'day_start_date': '2026-12-12', 'layer': 'consensus', 'mev_block_count': 2008, 'missed_slot_count': 6, 'orphaned_block_count': 3, 'updated_date_time': 1797121668}, {'avg_blob_count': 6, 'avg_gas_used': 33953272.333333336, 'avg_mev_value_eth': 0.0035060393292669044, 'blob_count': 18, 'block_count': 3, 'block_first_seen_p50_ms': 1487.5, 'block_first_seen_p90_ms': 1488.7, 'client': 'caplin', 'day_start_date': '2026-12-13', 'layer': 'consensus', 'mev_block_count': 3, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1797208083}, {'avg_blob_count': 2.75, 'avg_gas_used': 32254049.5, 'avg_mev_value_eth': 0.0034663991155335977, 'blob_count': 11, 'block_count': 4, 'block_first_seen_p50_ms': 1413.5, 'block_first_seen_p90_ms': 1809.9, 'client': 'grandine', 'day_start_date': '2026-12-13', 'layer': 'consensus', 'mev_block_count': 4, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1797208083}, {'avg_blob_count': 3.510272071071627, 'avg_gas_used': 29641771.486951694, 'avg_mev_value_eth': 0.012522304517542571, 'blob_count': 6322, 'block_count': 1801, 'block_first_seen_p50_ms': 1509, 'block_first_seen_p90_ms': 3194.5, 'client': 'lighthouse', 'day_start_date': '2026-12-13', 'layer': 'consensus', 'mev_block_count': 1669, 'missed_slot_count': 1, 'orphaned_block_count': 2, 'updated_date_time': 1797208083}, {'avg_blob_count': 3.9358974358974357, 'avg_gas_used': 31718480.042735044, 'avg_mev_value_eth': 0.009235414049076738, 'blob_count': 921, 'block_count': 234, 'block_first_seen_p50_ms': 1553.25, 'block_first_seen_p90_ms': 1766.0000000000002, 'client': 'lodestar', 'day_start_date': '2026-12-13', 'layer': 'consensus', 'mev_block_count': 228, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1797208083}, {'avg_blob_count': 3.478134110787172, 'avg_gas_used': 27340252.361516036, 'avg_mev_value_eth': 0.008730692133841145, 'blob_count': 1193, 'block_count': 343, 'block_first_seen_p50_ms': 2084, 'block_first_seen_p90_ms': 2419.3, 'client': 'nimbus', 'day_start_date': '2026-12-13', 'layer': 'consensus', 'mev_block_count': 294, 'missed_slot_count': 0, 'orphaned_block_count': 0, 'updated_date_time': 1797208083}, {'avg_blob_count': 3.631885593220339, 'avg_gas_used': 30048503.297669493, 'avg_mev_value_eth': 0.008592514054417839, 'blob_count': 6857, 'block_count': 1888, 'block_first_seen_p50_ms': 1685.25, 'block_first_seen_p90_ms': 3092.6499999999996, 'client': 'prysm', 'day_start_date': '2026-12-13', 'layer': 'consensus', 'mev_block_count': 1743, 'missed_slot_count': 2, 'orphaned_block_count': 0, 'updated_date_time': 1797208083}, {'avg_blob_count': 3.883660130718954, 'avg_gas_used': 31269478.08366013, 'avg_mev_value_eth': 0.010655161474306247, 'blob_count': 2971, 'block_count': 765, 'block_first_seen_p50_ms': 1467.5, 'block_first_seen_p90_ms': 3068, 'client': 'teku', 'day_start_date': '2026-12-13', 'layer': 'consensus', 'mev_block_count': 740, 'missed_slot_count': 1, 'orphaned_block_count': 0, 'updated_date_time': 1797208083}, {'avg_blob_count': 3.7756529850746268, 'avg_gas_used': 31425705.66791045, 'avg_mev_value_eth': 0.010950554579208337, 'blob_count': 8095, 'block_count': 2144, 'block_first_seen_p50_ms': 2269, 'block_first_seen_p90_ms': 3151.85, 'client': 'unknown', 'day_start_date': '2026-12-13', 'layer': 'consensus', 'mev_block_count': 2060, 'missed_slot_count': 10, 'orphaned_block_count': 2, 'updated_date_time': 1797208083}]}
    print_data("fetch", response)
    return response
  else:
    day1 = time.strftime("%Y-%m-%d", time.localtime(time.time() - (86400*1))) # yyyy-mm-dd
    day2 = time.strftime("%Y-%m-%d", time.localtime(time.time() - (86400*2)))
    day3 = time.strftime("%Y-%m-%d", time.localtime(time.time() - (86400*3)))
    day4 = time.strftime("%Y-%m-%d", time.localtime(time.time() - (86400*4)))
    day5 = time.strftime("%Y-%m-%d", time.localtime(time.time() - (86400*5)))
    day6 = time.strftime("%Y-%m-%d", time.localtime(time.time() - (86400*6)))
    day7 = time.strftime("%Y-%m-%d", time.localtime(time.time() - (86400*7)))
    days = "%2C".join([day1,day2,day3,day4,day5,day6,day7])
    url = 'https://lab.ethpandaops.io/api/v1/mainnet/fct_block_proposal_by_client_daily?day_start_date_in_values=' + days + '&layer_eq=consensus&page_size=10000'
    response = fetch(url, "GET")
    response["data"] = response["data"]["fct_block_proposal_by_client_daily"]
    # print(response)
    return response

def process_ethpandaops_marketshare_data(raw_data):
  # example ethpandaops raw data:
    # raw_data = {'status': 200, 'attempts': 1, 'data': [
    #   {
    #     'avg_blob_count': 8,
    #     'avg_gas_used': 19677026,
    #     'avg_mev_value_eth': 0.009640095550329207,
    #     'blob_count': 16,
    #     'block_count': 2,
    #     'block_first_seen_p50_ms': 2095.5,
    #     'block_first_seen_p90_ms': 2604.7000000000003,
    #     'client': 'caplin',
    #     'day_start_date': '2026-12-07',
    #     'layer': 'consensus',
    #     'mev_block_count': 2,
    #     'missed_slot_count': 0,
    #     'orphaned_block_count': 0,
    #     'updated_date_time': 1796693214
    #   },
    #   {
    #     'avg_blob_count': 7.428571428571429,
    #     'avg_gas_used': 25245912.14285714,
    #     'avg_mev_value_eth': 0.010870900444174676,
    #     'blob_count': 52,
    #     'block_count': 7,
    #     'block_first_seen_p50_ms': 1432,
    #     'block_first_seen_p90_ms': 2301.2000000000007,
    #     'client': 'grandine',
    #     'day_start_date': '2026-12-07',
    #     'layer': 'consensus',
    #     'mev_block_count': 4,
    #     'missed_slot_count': 0,
    #     'orphaned_block_count': 0,
    #     'updated_date_time': 1796693214
    #   }
    #   ...
    # ]}

  threshold_percentage = 0.5 # represented as a percent, not a decimal
  sample_size = 0
  reformatted_data = []
  filtered_data = [{"name": "other", "value": 0}]
  marketshare_data = []
  extra_data = {}
  final_data = {}

  # reformat data into a list of dicts
  totals = defaultdict(int)
  for item in raw_data["data"]:
    if item["client"].lower() != "unknown":
      totals[item["client"].lower()] += item["block_count"]
      sample_size += item["block_count"]
  reformatted_data = [
    {"name": name, "value": value}
    for name, value in totals.items()
  ]
  # pprint(["reformatted_data", reformatted_data])
  # pprint(["sample_size", sample_size])

  # filter out items either under the threshold and not in the main_cl_clinets list
  for item in reformatted_data:
    if item["name"] in main_cl_clinets:
      filtered_data.append({"name": item["name"], "value": item["value"]})
    # elif item["name"] == "unknown":
    #   continue
    elif (item["value"] / sample_size * 100) >= threshold_percentage:
      filtered_data.append({"name": item["name"], "value": item["value"]})
    else:
      filtered_data[0]["value"] += item["value"]
  # pprint(["filtered_data", filtered_data])

  # calculate the marketshare for each client
  for item in filtered_data:
    marketshare = item["value"] / sample_size
    marketshare_data.append({"name": item["name"], "value": marketshare})
  # pprint(["marketshare_data", marketshare_data])

  # sort the list by marketshare descending
  sorted_data = sorted(marketshare_data, key=lambda k : k['value'], reverse=True)
  # pprint(["sorted_data", sorted_data])

  # supplemental data
  extra_data["data_source"] = "ethpandaops"
  extra_data["has_majority"] = False
  extra_data["has_supermajority"] = False
  extra_data["danger_client"] = ""
  if sorted_data[0]["value"] >= .50:
    extra_data["has_majority"] = True
    extra_data["danger_client"] = sorted_data[0]["name"]
  if sorted_data[0]["value"] >= .66:
    extra_data["has_supermajority"] = True
  extra_data["top_client"] = sorted_data[0]["name"]
  # pprint(["extra_data", extra_data])

  # create final data dict
  final_data["distribution"] = sorted_data
  final_data["other"] = extra_data
  print_data("processed", final_data, "final_data_ethpandaops")

  return final_data

def ethpandaops_marketshare():
  raw_data = get_ethpandaops_marketshare_data()
  save_to_file("../_data/raw/ethpandaops_raw.json", raw_data["data"])
  processed_data = process_ethpandaops_marketshare_data(raw_data)
  save_to_file("../_data/ethpandaops.json", processed_data)


########################################


def get_data():
  # if day == "Saturday" or current_time < 1747032025:
  migalabs_marketshare()
  probelab_marketshare()
  ethpandaops_marketshare()


get_data()


