from app import create_app

app = create_app('development')
print('App created successfully!')
print('Routes:')
with app.app_context():
    for rule in app.url_map.iter_rules():
        print(f'  {rule.endpoint}: {rule}')

print()
print('Health check:')
with app.test_client() as client:
    response = client.get('/health')
    print(f'  Status: {response.status_code}')
    print(f'  Body: {response.get_json()}')