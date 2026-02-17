from transformers import AutoTokenizer, AutoModelForCausalLM


model_name = "openchat/openchat-3.5-0106"
tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype="auto", device_map="cpu",low_cpu_mem_usage=True)


def generate_response(query, context=None):
    prompt = f"### Instruction:\n{query}\n\n### Response:"
    if context:
        prompt = f"### Context:\n{context}\n\n{prompt}"

    length=len(prompt)*2
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=1024)
    inputs = {key: val.to(model.device) for key, val in inputs.items()}

    outputs = model.generate(
        **inputs,
        max_new_tokens=length,
        do_sample=True,
        top_k=5,
        temperature=0.7,
        top_p=0.9,
        pad_token_id=tokenizer.eos_token_id
    )

    generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
    return generated_text.split("### Response:")[-1].strip()
