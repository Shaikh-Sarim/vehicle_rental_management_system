-- VRMS manual seed data: five users, three customers, one staff member, and five vehicles/categories.
-- Run manually after migrations. Re-running is idempotent.

INSERT INTO users (full_name, email, password_hash, role, is_active, created_at, updated_at)
VALUES
  ('Admin User', 'admin@vrms.local', :'seed_password_hash', 'admin', true, NOW(), NOW()),
  ('Aisha Staff', 'aisha.staff@vrms.local', :'seed_password_hash', 'staff', true, NOW(), NOW()),
  ('Omar Customer', 'omar.customer@vrms.local', :'seed_password_hash', 'customer', true, NOW(), NOW()),
  ('Sara Customer', 'sara.customer@vrms.local', :'seed_password_hash', 'customer', true, NOW(), NOW()),
  ('Layla Customer', 'layla.customer@vrms.local', :'seed_password_hash', 'customer', true, NOW(), NOW())
ON CONFLICT (email) DO NOTHING;

INSERT INTO vehicle_categories (name, description, default_daily_rate, is_active)
VALUES
  ('Sedan', 'Comfortable executive and family sedans.', 65.00, true),
  ('SUV', 'Mid-size and premium sport utility vehicles.', 95.00, true),
  ('Van', 'Passenger and commercial vans.', 110.00, true),
  ('Luxury', 'Premium luxury vehicles.', 180.00, true),
  ('Compact', 'Efficient compact city vehicles.', 45.00, true)
ON CONFLICT (name) DO NOTHING;

INSERT INTO employees (user_id, employee_code, department, phone, employment_status, created_at)
SELECT u.id, v.employee_code, v.department, v.phone, 'active', NOW()
FROM (VALUES
  ('aisha.staff@vrms.local', 'EMP-001', 'Operations', '555-2001')
) AS v(email, employee_code, department, phone)
JOIN users u ON u.email = v.email
ON CONFLICT (employee_code) DO NOTHING;

INSERT INTO customers (user_id, phone, address, driving_license_number, license_expiry, created_at)
SELECT u.id, v.phone, v.address, v.license_number, v.license_expiry, NOW()
FROM (VALUES
  ('omar.customer@vrms.local', '555-3001', '12 Palm Avenue', 'DL-OMAR-001', DATE '2031-06-30'),
  ('sara.customer@vrms.local', '555-3002', '24 Cedar Road', 'DL-SARA-002', DATE '2032-03-31'),
  ('layla.customer@vrms.local', '555-3003', '38 River Street', 'DL-LAYLA-003', DATE '2031-11-30')
) AS v(email, phone, address, license_number, license_expiry)
JOIN users u ON u.email = v.email
ON CONFLICT (driving_license_number) DO NOTHING;

INSERT INTO vehicles (
  category_id, registration_number, brand, model, manufacturing_year, color,
  transmission, fuel_type, seating_capacity, daily_rate, vehicle_status, image_path,
  is_active, created_at, updated_at
)
SELECT c.id, v.registration_number, v.brand, v.model, v.manufacturing_year, v.color,
       v.transmission, v.fuel_type, v.seating_capacity, v.daily_rate, 'available', NULL,
       true, NOW(), NOW()
FROM (VALUES
  ('Sedan', 'VRMS-1001', 'Toyota', 'Camry', 2025, 'Graphite', 'Automatic', 'Petrol', 5, 70.00),
  ('SUV', 'VRMS-1002', 'Hyundai', 'Santa Fe', 2024, 'White', 'Automatic', 'Hybrid', 7, 105.00),
  ('Van', 'VRMS-1003', 'Mercedes-Benz', 'Vito', 2024, 'Silver', 'Automatic', 'Diesel', 8, 125.00),
  ('Luxury', 'VRMS-1004', 'BMW', '5 Series', 2025, 'Black', 'Automatic', 'Petrol', 5, 195.00),
  ('Compact', 'VRMS-1005', 'Honda', 'Civic', 2024, 'Champagne', 'Automatic', 'Hybrid', 5, 50.00)
) AS v(category_name, registration_number, brand, model, manufacturing_year, color, transmission, fuel_type, seating_capacity, daily_rate)
JOIN vehicle_categories c ON c.name = v.category_name
ON CONFLICT (registration_number) DO NOTHING;
