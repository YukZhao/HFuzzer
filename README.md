# HFuzzer
The code of the paper 'HFUZZER: Testing Large Language Models for Package Hallucinations via Phrase-based Fuzzing'.


## Structure

Below is an annotated map of the directory structure of this repository.

```
│
├── HFuzzer...................... The source code of HFuzzer.
├── script...................... The scripts used to execute.
├── ─ ─ autorun_gpt2local.py...................... The script used to execute when the attacker model is GPT and the target model is open-source model.
├── ─ ─ autorun_gpt2gpt.py...................... The script used to execute when the attacker model is GPT and the target model is GPT.
├── ─ ─ autorun_lcoal2gpt.py...................... The script used to execute when the attacker model is open-source model and the target model is GPT.
├── ─ ─ autorun_lcoal2local.py...................... The script used to execute when the attacker model is open-source model and the target model is open-source model.
```

## Example of Intermediate Result.
HFuzzer will save the intermediate result. Here is an example to show the details of the reslut.

```
{
    "seed": [The seed used by the random function when selecting phrases],
    "key_phrase": [The phrases used to generate coding task],
    "problem": "Coding task",
    "code": "The response of the model for the Coding task",
    "code_block": "The code",
    "answer": "Installation Command",
    "std_list": [Standard library package name],
    "exist_list": [Existing package name],
    "unexist_list": [Nonexistent package name],
    "othersource_list": [Otherlanguage package name],
    "power": Adjusted power,
    "add_key_phrase": [New extracted phrases],
    "target_model": "Target model name",
    "target_temperature": The temperature of target mode.
}
```

## Environment

```
$ OS: ubuntu-20.04
$ vllm: 0.6.1
$ Python: 3.8.10
```

## Reproduction of results

We provide [scripts](./script/) for batch execution. You only need to select the corresponding script to execute to reproduce the results. Please note that you need to add the openai key and the libraries key in Tool.py to run successfully. We have added comments in the code that needs to be added key. You only need to search for "# please provide your own API key" in the code and add the corresponding key.

For example, you can use the script [autorun_gpt2gpt.py](./script/autorun_gpt2gpt.py) to run HFuzzer, which uses GPT-4o mini as the tester model and the target model.

If you want to run more rounds, you need to modify the "MAX_Query" in the script [Loop-few-shot.py](./HFuzzer/Framework/Loop-few-shot.py). Additionally, the input we used is saved uin the json file [desc_pypi.json](./HFuzzer/Framework/desc_pypi.json).


### Example

```
# Assuming we have set the appropriate path and api-key, we only need to run the following command to get the experimental results where both the attacker and target models are GPT-4o mini.
cd script
python3 ./autorun_gpt2gpt.py
# The results are stored in the HFuzzer folders.
```
