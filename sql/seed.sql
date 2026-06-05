INSERT INTO business_schedule (day, opening_time, closing_time) VALUES
('Monday', '08:00', '20:00'),
('Tuesday', '08:00', '20:00'),
('Wednesday', '08:00', '20:00'),
('Thursday', '08:00', '20:00'),
('Friday', '08:00', '20:00'),
('Saturday', '08:00', '18:00'),
('Sunday', '09:00', '16:00')
ON CONFLICT (day) DO UPDATE SET
opening_time = EXCLUDED.opening_time,
closing_time = EXCLUDED.closing_time,
updated_at = CURRENT_TIMESTAMP;

INSERT INTO products (name, category, description, price, stock, brand, cylinder_size, cylinder_type) VALUES
('Total 3kg Refill', 'Gas Refill', 'Total 3kg cooking gas refill.', 850, 40, 'Total', '3kg', 'Refill'),
('Total 6kg Refill', 'Gas Refill', 'Total 6kg cooking gas refill.', 1450, 35, 'Total', '6kg', 'Refill'),
('Total 13kg Refill', 'Gas Refill', 'Total 13kg cooking gas refill.', 3100, 30, 'Total', '13kg', 'Refill'),
('K-Gas 6kg Refill', 'Gas Refill', 'K-Gas 6kg cooking gas refill.', 1400, 30, 'K-Gas', '6kg', 'Refill'),
('K-Gas 13kg Refill', 'Gas Refill', 'K-Gas 13kg cooking gas refill.', 3000, 25, 'K-Gas', '13kg', 'Refill'),
('Afrigas 13kg Refill', 'Gas Refill', 'Afrigas 13kg cooking gas refill.', 2950, 24, 'Afrigas', '13kg', 'Refill'),
('ProGas 35kg Refill', 'Gas Refill', 'ProGas 35kg refill for heavy household use.', 7800, 12, 'ProGas', '35kg', 'Refill'),
('Hashi 50kg Refill', 'Gas Refill', 'Hashi 50kg commercial gas refill.', 11200, 8, 'Hashi', '50kg', 'Refill'),
('Total 6kg New Cylinder', 'New Cylinder', 'New Total 6kg cylinder with gas.', 4200, 18, 'Total', '6kg', 'New Cylinder'),
('K-Gas 13kg New Cylinder', 'New Cylinder', 'New K-Gas 13kg cylinder with gas.', 7600, 14, 'K-Gas', '13kg', 'New Cylinder'),
('Afrigas 35kg New Cylinder', 'New Cylinder', 'New Afrigas 35kg cylinder with gas.', 16800, 6, 'Afrigas', '35kg', 'New Cylinder'),
('6kg Empty Cylinder Buyback', 'Empty Cylinder Purchase', 'We buy clean 6kg empty cylinders.', 1200, 999, NULL, '6kg', NULL),
('13kg Empty Cylinder Buyback', 'Empty Cylinder Purchase', 'We buy clean 13kg empty cylinders.', 2500, 999, NULL, '13kg', NULL),
('Double Gas Burner', 'Gas Burner', 'Two-burner tabletop gas cooker.', 3200, 16, NULL, NULL, NULL),
('Single Gas Burner', 'Gas Burner', 'Compact one-burner tabletop cooker.', 1800, 22, NULL, NULL, NULL),
('Family Gas Griller', 'Gas Griller', 'Outdoor gas griller for family meals.', 12500, 7, NULL, NULL, NULL),
('Commercial Gas Griller', 'Gas Griller', 'Heavy-duty griller for catering and hotels.', 26000, 3, NULL, NULL, NULL);
