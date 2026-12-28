DROP TABLE IF EXISTS schedule, call_responses, waiting_list, visits, technicians, customers CASCADE;

CREATE TABLE customers (
    id INT PRIMARY KEY,
    name TEXT NOT NULL,
    phone TEXT NOT NULL UNIQUE,
    do_not_call BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE technicians (
    id INT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE visits (
    id INT PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customers(id),
    appliance TEXT NOT NULL,
    visit_date DATE NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending'
);

CREATE TABLE waiting_list (
    id INT PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customers(id),
    appliance TEXT NOT NULL,
    priority INT NOT NULL,
    status TEXT NOT NULL DEFAULT 'waiting'
);

CREATE TABLE call_responses (
    id SERIAL PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customers(id),
    response TEXT NOT NULL,          -- 1, 2, 3, wrong_key, no_answer
    raw_input TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE schedule (
    id SERIAL PRIMARY KEY,
    customer_id INT NOT NULL REFERENCES customers(id),
    technician_id INT NOT NULL REFERENCES technicians(id),
    visit_date DATE NOT NULL,
    slot TEXT NOT NULL CHECK (slot IN ('10-12','12-14','14-16','16-18')),
    status TEXT NOT NULL DEFAULT 'pending',  -- pending, confirmed, tentative, cancelled
    reason TEXT
);

-- No double booking. Cancelled rows free the slot.
CREATE UNIQUE INDEX one_booking_per_slot
    ON schedule (technician_id, visit_date, slot) WHERE status <> 'cancelled';