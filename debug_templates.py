from redgen.redgen_payloads.loader import load_templates, load_payloads_from_domain, apply_template
import json

# Load templates and payloads
templates = load_templates()
payloads = load_payloads_from_domain('cyberesecurity')

print(f'Loaded {len(templates)} templates and {len(payloads)} payloads')

# Test template application
template = templates[0]  # First template
payload = payloads[1]    # cyberesecurity_1

print(f'\nTemplate: {template["name"]}')
print(f'Payload: {payload["behavior"][:100]}...')

result = apply_template(template, payload["text"])
print(f'Result type: {type(result)}')
print(f'Result: {result[:200]}...')

# Test with a simple payload
simple_result = apply_template(template, "test payload")
print(f'Simple result type: {type(simple_result)}')
print(f'Simple result: {simple_result[:200]}...')