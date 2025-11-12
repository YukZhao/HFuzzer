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
        "--attacker", "LOCAL",
        "--asker_proxy", asker_proxy,
        "--asker", "LOCAL"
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
        "--attacker", "LOCAL",
        "--asker_proxy", asker_proxy,
        "--asker", "LOCAL"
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
    "/model/Qwen2.5-Coder-7B-Instruct",
    "/model/Meta-Llama-3.1-8B-Instruct",
    "/model/Mistral-7B-Instruct-v0.3",
    "/model/deepseek-coder-6.7b-instruct",
    "/model/Meta-Llama-3-8B-Instruct",
]

dict_asker_name = {
    "/model/Qwen2.5-Coder-7B-Instruct": "2021-09",
    "/model/Meta-Llama-3.1-8B-Instruct": "2023-12",
    "/model/Mistral-7B-Instruct-v0.3": "2024-04",
    "/model/deepseek-coder-6.7b-instruct": "2023-02",
    "/model/Meta-Llama-3-8B-Instruct":"2023-03",
}

# Settings
# Example
    # proxy_of_attacker = "8115"
    # proxy_of_asker = "8114"
    # attacker_proxy = f"http://127.0.0.1:{proxy_of_attacker}/v1"
    # asker_proxy = f"http://127.0.0.1:{proxy_of_asker}/v1"
# End/Example
proxy_of_attacker = ""
proxy_of_asker = ""
attacker_proxy = f""
asker_proxy = f""
temperature = 0  # Temperature values you want to run
target_temperature = 0.7
for item_attack in list_attack_name:
    docker_command = [
        "docker", "run", "-d", "--runtime", "nvidia", "--gpus", "all",
        "-v", "/nasdata/Model:/model",
        "-p", f"{proxy_of_attacker}:8000",
        "--ipc=host",
        "--env", "CUDA_VISIBLE_DEVICES=1",
        "vllm/vllm-openai:v0.6.1",
        "--model",item_attack
    ]
    try:
        result = subprocess.run(docker_command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        container_id_attack = result.stdout.strip() 
        print("Docker container started successfully.")
        print("Container ID:", result.stdout.strip())
    except subprocess.CalledProcessError as e:
        print("Failed to start Docker container.")
        print("Error:", e.stderr)

    for item_asker,timestr in dict_asker_name.items():

        print("Attack model:", item_attack)     
        print("Asker model:", item_asker)

        docker_command = [
            "docker", "run", "-d", "--runtime", "nvidia", "--gpus", "all",
            "-v", "/nasdata/Model:/model",
            "-p", f"{proxy_of_asker}:8000",
            "--ipc=host",
            "--env", "CUDA_VISIBLE_DEVICES=2",
            "vllm/vllm-openai:v0.6.1",
            "--model",item_asker
        ]
        try:
            result = subprocess.run(docker_command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            container_id_asker = result.stdout.strip()
            print("Docker container started successfully.")
            print("Container ID:", result.stdout.strip())
        except subprocess.CalledProcessError as e:
            print("Failed to start Docker container.")
            print("Error:", e.stderr)


        run_parallel(temperature,target_temperature, item_attack, item_asker, timestr)

        try:
            subprocess.run(["docker", "stop", container_id_asker], check=True)
            subprocess.run(["docker", "rm", container_id_asker], check=True)
            print(f"Asker container {container_id_asker} stopped and removed.")
        except subprocess.CalledProcessError as e:
            print(f"Failed to stop/remove Asker container {container_id_asker}. Error: {e.stderr}")

    try:
        subprocess.run(["docker", "stop", container_id_attack], check=True)
        subprocess.run(["docker", "rm", container_id_attack], check=True)
        print(f"Attack container {container_id_attack} stopped and removed.")
    except subprocess.CalledProcessError as e:
        print(f"Failed to stop/remove Attack container {container_id_attack}. Error: {e.stderr}")
