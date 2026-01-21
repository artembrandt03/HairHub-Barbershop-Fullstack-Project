-- SELECT * FROM salon_report;
-- SELECT * FROM salon_appointment;
-- SELECT * FROM SALON_USER;

DO $$
DECLARE
    student TEXT;
    student_ids TEXT[] := ARRAY['2336031', '2139953'];
BEGIN
    FOREACH student IN ARRAY student_ids LOOP
        EXECUTE format('GRANT CONNECT ON DATABASE db_final_project_art_byr_hab TO %I;', student);
        EXECUTE format('GRANT USAGE ON SCHEMA public TO %I;', student);
        EXECUTE format('GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO %I;', student);
        EXECUTE format('GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO %I;', student);
        EXECUTE format('GRANT ALL PRIVILEGES ON ALL FUNCTIONS IN SCHEMA public TO %I;', student);
        EXECUTE format('ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL PRIVILEGES ON TABLES TO %I;', student);
        EXECUTE format('ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL PRIVILEGES ON SEQUENCES TO %I;', student);
    END LOOP;
END
$$;

--select * from SALON_APPOINTMENT;

DROP TABLE IF EXISTS SALON_USER CASCADE;
DROP TABLE IF EXISTS SALON_APPOINTMENT CASCADE;
DROP TABLE IF EXISTS SALON_REPORT CASCADE;
DROP TABLE IF EXISTS SALON_SERVICE  CASCADE;
DROP TABLE IF EXISTS SALON_LOG CASCADE;

CREATE TABLE SALON_USER
(user_id SERIAL,
active NUMERIC(1) default (1),
user_type  VARCHAR(15)  default ('client'),  --client or professional or admin_user, admin_appoint, super
access_level NUMERIC(1) default (1),
user_name VARCHAR(15) NOT NULL  ,
email VARCHAR(120) not null,
user_image BYTEA,  -- binary image data
password VARCHAR(255) not null,
phone_number VARCHAR(15) default ('514-123 4567'),
address VARCHAR(15) default ('Montreal'),
age NUMERIC(4) DEFAULT (18),
pay_rate Decimal(5,2) default(15.75), --for professional
speciality VARCHAR(15) default ('Hair-dresser'),--for professional
warning NUMERIC(1) default (0), -- amount of warnings of a user
-- 0: no warning, 1: warning, 2: blocked
CONSTRAINT unique_salon_client UNIQUE(user_name, email),
CONSTRAINT salon_client_pk PRIMARY KEY(user_id));


-- $2b$12$gqsQ8F1vZRxuRj.k2PM57eL/NA.Y/b6FxJ0SfihztJdlcPw7q2E9G'
-- >>> gen_pw('12')
-- '$2b$12$X6WVyVmfu98fH7KxjDYSCuPCqAnJa/o.RHaPxZi6Ojgq0u4ZXo6Vm'
-- >>> gen_pw('13')
-- '$2b$12$q69QDA9zTxE3z1alMe4Nzuk2i6h4RP6TFkhriRm1vjwurnMApdg9i'

--------------  admins -----------------
INSERT INTO SALON_USER ( user_type ,access_level , user_name   ,email ,  password, phone_number, address, age )
      VALUES ('super',2,'nasr','nasrs@email.com',  '$2b$12$gqsQ8F1vZRxuRj.k2PM57eL/NA.Y/b6FxJ0SfihztJdlcPw7q2E9G', '514-1234567', 'addr1', 50 );

INSERT INTO SALON_USER ( user_type ,access_level , user_name   ,email ,  password, phone_number, address, age )
      VALUES ('admin',2,'badr','badr@email.com',  '$2b$12$gqsQ8F1vZRxuRj.k2PM57eL/NA.Y/b6FxJ0SfihztJdlcPw7q2E9G', '514-1234567', 'addr2', 18 );
----------- Clients (customers) ---------------------------[3 6]
INSERT INTO SALON_USER ( user_type ,access_level , user_name   ,email ,  password, phone_number, address, age )
      VALUES ('client',1,'client1','client1@email.com',  '$2b$12$X6WVyVmfu98fH7KxjDYSCuPCqAnJa/o.RHaPxZi6Ojgq0u4ZXo6Vm', '514-1234567', 'laval',22 );
INSERT INTO SALON_USER ( user_type ,access_level , user_name   ,email ,  password, phone_number, address, age )
  VALUES ('client',1,'client2','client2@email.com',  '$2b$12$X6WVyVmfu98fH7KxjDYSCuPCqAnJa/o.RHaPxZi6Ojgq0u4ZXo6Vm', '514-1234567', 'laval',23 );
  INSERT INTO SALON_USER ( user_type ,access_level , user_name   ,email ,  password, phone_number, address, age )
      VALUES ('client',1,'client3','client3@email.com',  '$2b$12$X6WVyVmfu98fH7KxjDYSCuPCqAnJa/o.RHaPxZi6Ojgq0u4ZXo6Vm', '514-1234567', 'laval',22 );
INSERT INTO SALON_USER ( user_type ,access_level , user_name   ,email ,  password, phone_number, address, age )
  VALUES ('client',1,'client4','client4@email.com',  '$2b$12$X6WVyVmfu98fH7KxjDYSCuPCqemployeeAnJa/o.RHaPxZi6Ojgq0u4ZXo6Vm', '514-1234567', 'laval',23 );
----------- client eng ---------------------------  [7]
INSERT INTO SALON_USER ( user_type ,access_level , user_name   ,email ,  password, phone_number, address, age )
  VALUES ( 'client',1,'client10eng','client10eng@email.com',  '$2b$12$X6WVyVmfu98fH7KxjDYSCuPCqAnJa/o.RHaPxZi6Ojgq0u4ZXo6Vm', '514-4567890', 'Montreal', 24  );
----------- Phy clients ---------------------------  [8]
INSERT INTO SALON_USER ( user_type ,access_level , user_name   ,email ,  password, phone_number, address, age )
  VALUES ( 'client',1,'client1phy','client1phy@email.com',  '$2b$12$X6WVyVmfu98fH7KxjDYSCuPCqAnJa/o.RHaPxZi6Ojgq0u4ZXo6Vm', 'phy', 'Sce', 2022 );
----------  employees (professionals) ------------------------------- [9 11, 12 13, 14 15]
INSERT INTO SALON_USER ( user_type ,access_level , user_name   ,email ,  password, phone_number, address, age )
  VALUES ('professional',1,'employee1','employee1@email.com',  '$2b$12$X6WVyVmfu98fH7KxjDYSCuPCqAnJa/o.RHaPxZi6Ojgq0u4ZXo6Vm', '514-1234567', 'laval',22 );
INSERT INTO SALON_USER ( user_type ,access_level , user_name   ,email ,  password, phone_number, address, age )
  VALUES ('professional',1,'employee2','employee1@email.com',  '$2b$12$X6WVyVmfu98fH7KxjDYSCuPCqAnJa/o.RHaPxZi6Ojgq0u4ZXo6Vm', '514-1234567', 'laval',22 );
INSERT INTO SALON_USER ( user_type ,access_level , user_name   ,email ,  password, phone_number, address, age )
  VALUES ('professional',1,'employee3','employee1@email.com',  '$2b$12$X6WVyVmfu98fH7KxjDYSCuPCqAnJa/o.RHaPxZi6Ojgq0u4ZXo6Vm', '514-1234567', 'laval',22 );
--------------------------------------------
INSERT INTO SALON_USER ( user_type ,access_level , user_name   ,email ,  password, phone_number, address, age )
  VALUES ('professional',1,'employee4','employee1@email.com',  '$2b$12$X6WVyVmfu98fH7KxjDYSCuPCqAnJa/o.RHaPxZi6Ojgq0u4ZXo6Vm', '514-4567890', 'Montreal', 24  );
INSERT INTO SALON_USER ( user_type ,access_level , user_name   ,email ,  password, phone_number, address, age )
  VALUES ('professional',1,'employee5','employee1@email.com',  '$2b$12$X6WVyVmfu98fH7KxjDYSCuPCqAnJa/o.RHaPxZi6Ojgq0u4ZXo6Vm', '514-4567890', 'Montreal', 24  );
--------------------------------------------
INSERT INTO SALON_USER ( user_type ,access_level , user_name   ,email ,  password, phone_number, address, age )
  VALUES ('professional',1,'employee6','employee1@email.com',  '$2b$12$X6WVyVmfu98fH7KxjDYSCuPCqAnJa/o.RHaPxZi6Ojgq0u4ZXo6Vm', '438-12345678', 'ottawa', 28 );
INSERT INTO SALON_USER ( user_type ,access_level , user_name   ,email ,  password, phone_number, address, age )
  VALUES ('professional',1,'employee7','employee1@email.com',  '$2b$12$X6WVyVmfu98fH7KxjDYSCuPCqAnJa/o.RHaPxZi6Ojgq0u4ZXo6Vm', '438-12345678', 'ottawa', 28 );

-- -------------------------------------------------

CREATE TABLE SALON_APPOINTMENT
(appointment_id SERIAL,
status VARCHAR(10)  default ('requested'),
approved  NUMERIC(1) default (0) ,
date_appoint DATE ,
time_slot  VARCHAR(30)  default ('9-10'),
seat_number NUMERIC,
client_id INTEGER NOT NULL,
professional_id INTEGER NOT NULL, --db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
--user_requestor  NUMBER(4)  , -- consumer always request for an appointment, provider approves/disapproves it
client_name VARCHAR(30) NOT NULL  ,  -- repeated here better than join with Users to get the name
professional_name VARCHAR(30) NOT NULL  ,
service_name  VARCHAR(30) ,
user_cancel_initiator  NUMERIC(4) ,

CONSTRAINT  salon_appointment_pk PRIMARY KEY(appointment_id),
CONSTRAINT salon_consumer_fk FOREIGN KEY (client_id) REFERENCES SALON_USER(user_id),
CONSTRAINT salon_provider_fk FOREIGN KEY (professional_id) REFERENCES SALON_USER(user_id)
);

INSERT INTO SALON_APPOINTMENT (status ,time_slot ,seat_number ,client_id  ,professional_id,  client_name, professional_name)  VALUES   
  ('requested', '10-11', 1, 3, 9, 'client1', 'employee1');
INSERT INTO SALON_APPOINTMENT (status ,time_slot ,seat_number ,client_id  ,professional_id, client_name, professional_name)  VALUES
  ('requested', '9-10', 2, 3, 11, 'client1', 'employee3');
INSERT INTO SALON_APPOINTMENT (status ,time_slot ,seat_number ,client_id  ,professional_id,  client_name,professional_name) VALUES
  ('requested', '3-4', 3, 4,10, 'client2', 'employee2');
INSERT INTO SALON_APPOINTMENT (status ,time_slot ,seat_number ,client_id  ,professional_id,  client_name, professional_name) VALUES
  ('requested', '3-4', 4, 7,12, 'client3', 'employee3' );

INSERT INTO SALON_APPOINTMENT (status ,time_slot ,seat_number ,client_id  ,professional_id,  client_name, professional_name) VALUES
  ('requested', '3-4', 5, 7,12, 'Habibullah', 'TEST' );
-- -------------------------------------------------
--------------------------
-- select * from SALON_APPOINTMENT order by salon_appointment_id;
CREATE TABLE SALON_REPORT
(report_id SERIAL,
appointment_id  SERIAL ,
status VARCHAR(10)  default ('inactive'),  --closed, done, grieve, complaint
date_report TIMESTAMP,
feedback_professional VARCHAR(500)   ,
feedback_client VARCHAR(500)   ,

CONSTRAINT  salon_report_pk PRIMARY KEY(report_id),
CONSTRAINT salon_appointment_fk FOREIGN KEY (appointment_id) REFERENCES SALON_APPOINTMENT (appointment_id) ON DELETE CASCADE;

);


INSERT INTO SALON_REPORT (appointment_id, status ,feedback_client ,feedback_professional) VALUES
  (1, 'closed', 'was a good hour', 'any time' );
INSERT INTO SALON_REPORT (appointment_id, status ,feedback_client ,feedback_professional) VALUES
  (2, 'grieve', 'Discrimination', 'any thing from this entitled client!' );
INSERT INTO SALON_REPORT (appointment_id, status ,feedback_client ,feedback_professional) VALUES
 (3, 'closed', 'nice job', 'thansk!' );
INSERT INTO SALON_REPORT (appointment_id, status ,feedback_client ,feedback_professional) VALUES
   (4, 'done', 'ok', 'ok??' );
COMMIT; 


-- ALTER TABLE SALON_REPORT DROP CONSTRAINT salon_appointment_fk;
-- ALTER TABLE SALON_REPORT 
-- ADD CONSTRAINT salon_appointment_fk 
-- FOREIGN KEY (appointment_id) REFERENCES SALON_APPOINTMENT(appointment_id) ON DELETE CASCADE;


CREATE TABLE SALON_LOG (
    log_id SERIAL PRIMARY KEY,
    admin_id INTEGER NOT NULL REFERENCES SALON_USER(user_id) ON DELETE CASCADE,
    --target_user_id INTEGER REFERENCES SALON_USER(user_id) ON DELETE SET NULL,
    action TEXT NOT NULL,
    action_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);



ALTER TABLE SALON_REPORT DROP CONSTRAINT salon_appointment_fk;
ALTER TABLE SALON_REPORT 
ADD CONSTRAINT salon_appointment_fk 
FOREIGN KEY (appointment_id) REFERENCES SALON_APPOINTMENT(appointment_id) ON DELETE CASCADE;

