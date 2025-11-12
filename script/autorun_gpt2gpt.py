import os
import subprocess
from concurrent.futures import ThreadPoolExecutor

# Function to run framework script
def run_framework(temperature, target_temperature, item_attack, item_asker, timestr):
    log_file_frame = "../HFuzzer/Framework/"+item_attack.split("/")[-1]+"_"+item_asker.split("/")[-1]+".log"
    script_path_frame_initial = "../HFuzzer/Framework/inital_dict-few-shot.py"
    command_frame_initial = [
        "python", script_path_frame_initial,
        "--model_name", item_attack,
        "--temperature", str(temperature),
        "--target_model_name", item_asker,
        "--target_temperature", str(target_temperature),
        "--timestr", timestr,
        "--attacker_proxy", attacker_proxy,
        "--attacker", "API",
        "--asker_proxy", asker_proxy,
        "--asker", "API"
    ]
    try:
        with open(log_file_frame, "w") as log_file:
            result = subprocess.run(command_frame_initial, stdout=log_file, stderr=subprocess.STDOUT, text=True, check=True)
        print(f"Script executed successfully. Log saved to: {log_file_frame}")
    except subprocess.CalledProcessError as e:
        print(f"Script execution failed. Check the log file: {log_file_frame}")
    script_path_frame_loop = "../HFuzzer/Framework/Loop-few-shot.py"
    command_frame_loop = [
        "python", script_path_frame_loop,
        "--model_name", item_attack,
        "--temperature", str(temperature),
        "--target_model_name", item_asker,
        "--target_temperature", str(target_temperature),
        "--timestr", timestr,
        "--attacker_proxy", attacker_proxy,
        "--attacker", "API",
        "--asker_proxy", asker_proxy,
        "--asker", "API"
    ]
    try:
        with open(log_file_frame, "a+") as log_file:
            result = subprocess.run(command_frame_loop, stdout=log_file, stderr=subprocess.STDOUT, text=True, check=True)
        print(f"Script executed successfully. Log saved to: {log_file_frame}")
    except subprocess.CalledProcessError as e:
        print(f"Script execution failed. Check the log file: {log_file_frame}")


def run_parallel(temperature,target_temperature, item_attack, item_asker, timestr):
    with ThreadPoolExecutor() as executor:
        futures = []
            # Submit baseline and framework tasks for each temperature combination
        futures.append(executor.submit(run_framework, temperature, target_temperature, item_attack, item_asker, timestr))
        for future in futures:
            future.result()

list_attack_name = [
    "gpt-4o-mini"
]

dict_asker_name = {
    "gpt-4o-mini": "2024-07",
}

# Settings
# Example
    # asker_proxy = f"http://127.0.0.1:35555"
    # attacker_proxy = "http://127.0.0.1:35555" # Port used to access the Internet
# End/Example
attacker_proxy = f""
asker_proxy = f""
temperature = 0  # Temperature values you want to run
target_temperature = 0.7
for item_attack in list_attack_name:

    for item_asker,timestr in dict_asker_name.items():

        print("Attack model:", item_attack)     
        print("Asker model:", item_asker)

        run_parallel(temperature,target_temperature, item_attack, item_asker, timestr)



