-- AI for Citizen - MySQL 8.0+ Relational Database Schema
-- Covers all 15 core tables + supporting language & system error tables

CREATE DATABASE IF NOT EXISTS ai_for_citizen
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
USE ai_for_citizen;

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(180) NOT NULL UNIQUE,
  phone_encrypted TEXT NULL,
  password_hash VARCHAR(255) NOT NULL,
  preferred_language VARCHAR(10) NOT NULL DEFAULT 'en',
  state VARCHAR(80) NULL,
  district VARCHAR(80) NULL,
  occupation VARCHAR(80) NULL,
  education_level VARCHAR(80) NULL,
  age_group VARCHAR(40) NULL,
  income_category_encrypted TEXT NULL,
  consent_given BOOLEAN NOT NULL DEFAULT FALSE,
  consent_timestamp DATETIME NULL,
  accessibility_prefs_json TEXT NOT NULL,
  role VARCHAR(20) NOT NULL DEFAULT 'citizen',
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS administrators (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL UNIQUE,
  department VARCHAR(120) NOT NULL DEFAULT 'Digital Citizen Services',
  admin_level VARCHAR(40) NOT NULL DEFAULT 'verifier',
  can_approve_sources BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_admin_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS scheme_categories (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL UNIQUE,
  slug VARCHAR(100) NOT NULL UNIQUE,
  description TEXT NULL,
  icon VARCHAR(40) NOT NULL DEFAULT 'shield',
  display_order INT NOT NULL DEFAULT 0
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS approved_information_sources (
  id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(200) NOT NULL,
  source_type VARCHAR(50) NOT NULL DEFAULT 'official_portal',
  publisher VARCHAR(160) NOT NULL,
  source_url VARCHAR(500) NULL,
  document_path VARCHAR(500) NULL,
  extracted_text LONGTEXT NULL,
  approval_status VARCHAR(20) NOT NULL DEFAULT 'pending',
  approved_by INT NULL,
  approved_at DATETIME NULL,
  is_sample_demo BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_source_status (approval_status),
  CONSTRAINT fk_source_approver FOREIGN KEY (approved_by) REFERENCES administrators(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS government_schemes (
  id INT AUTO_INCREMENT PRIMARY KEY,
  scheme_code VARCHAR(40) NOT NULL UNIQUE,
  title VARCHAR(200) NOT NULL,
  slug VARCHAR(200) NOT NULL UNIQUE,
  category_id INT NOT NULL,
  state VARCHAR(80) NOT NULL DEFAULT 'All India',
  target_audience VARCHAR(120) NOT NULL,
  description TEXT NOT NULL,
  benefits TEXT NOT NULL,
  application_procedure TEXT NOT NULL,
  preparation_instructions TEXT NOT NULL,
  important_instructions TEXT NOT NULL,
  official_url VARCHAR(500) NOT NULL,
  deadline_info VARCHAR(160) NOT NULL,
  deadline_verified BOOLEAN NOT NULL DEFAULT FALSE,
  source_id INT NOT NULL,
  last_verified_date VARCHAR(40) NOT NULL,
  verification_status VARCHAR(20) NOT NULL DEFAULT 'pending',
  is_sample_demo BOOLEAN NOT NULL DEFAULT TRUE,
  popularity_score INT NOT NULL DEFAULT 50,
  keywords TEXT NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_scheme_cat (category_id),
  INDEX idx_scheme_state (state),
  INDEX idx_scheme_status (verification_status),
  CONSTRAINT fk_scheme_category FOREIGN KEY (category_id) REFERENCES scheme_categories(id) ON DELETE RESTRICT,
  CONSTRAINT fk_scheme_source FOREIGN KEY (source_id) REFERENCES approved_information_sources(id) ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS eligibility_criteria (
  id INT AUTO_INCREMENT PRIMARY KEY,
  scheme_id INT NOT NULL,
  field_name VARCHAR(60) NOT NULL,
  label VARCHAR(120) NOT NULL,
  operator VARCHAR(20) NOT NULL DEFAULT 'in',
  expected_value VARCHAR(300) NOT NULL,
  question_prompt VARCHAR(255) NOT NULL,
  options_json TEXT NOT NULL,
  is_required BOOLEAN NOT NULL DEFAULT TRUE,
  explanation TEXT NOT NULL,
  CONSTRAINT fk_criteria_scheme FOREIGN KEY (scheme_id) REFERENCES government_schemes(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS required_documents (
  id INT AUTO_INCREMENT PRIMARY KEY,
  scheme_id INT NOT NULL,
  document_name VARCHAR(140) NOT NULL,
  is_mandatory BOOLEAN NOT NULL DEFAULT TRUE,
  why_required TEXT NOT NULL,
  what_it_is TEXT NOT NULL,
  preparation_tip TEXT NOT NULL,
  needs_verification BOOLEAN NOT NULL DEFAULT FALSE,
  CONSTRAINT fk_doc_scheme FOREIGN KEY (scheme_id) REFERENCES government_schemes(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS chat_conversations (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NULL,
  session_token VARCHAR(100) NOT NULL,
  title VARCHAR(200) NOT NULL DEFAULT 'Citizen Service Consultation',
  current_language VARCHAR(10) NOT NULL DEFAULT 'en',
  active_scheme_id INT NULL,
  context_json TEXT NOT NULL,
  status VARCHAR(30) NOT NULL DEFAULT 'active',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_conv_session (session_token),
  CONSTRAINT fk_conv_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_conv_scheme FOREIGN KEY (active_scheme_id) REFERENCES government_schemes(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS conversation_messages (
  id INT AUTO_INCREMENT PRIMARY KEY,
  conversation_id INT NOT NULL,
  sender VARCHAR(20) NOT NULL,
  language VARCHAR(10) NOT NULL DEFAULT 'en',
  original_text TEXT NOT NULL,
  transcript_confidence FLOAT NULL,
  was_corrected BOOLEAN NOT NULL DEFAULT FALSE,
  intent VARCHAR(60) NULL,
  sources_json TEXT NOT NULL,
  follow_up_field VARCHAR(60) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_msg_conv FOREIGN KEY (conversation_id) REFERENCES chat_conversations(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS service_cases (
  id INT AUTO_INCREMENT PRIMARY KEY,
  case_reference VARCHAR(40) NULL UNIQUE,
  user_id INT NULL,
  session_token VARCHAR(100) NOT NULL,
  scheme_id INT NOT NULL,
  conversation_id INT NULL,
  collected_profile_json TEXT NOT NULL,
  eligibility_status VARCHAR(40) NOT NULL DEFAULT 'more_information_required',
  matched_criteria_json TEXT NOT NULL,
  unverified_criteria_json TEXT NOT NULL,
  missing_fields_json TEXT NOT NULL,
  recommended_action TEXT NOT NULL,
  pdf_report_path VARCHAR(500) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_case_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_case_scheme FOREIGN KEY (scheme_id) REFERENCES government_schemes(id) ON DELETE CASCADE,
  CONSTRAINT fk_case_conv FOREIGN KEY (conversation_id) REFERENCES chat_conversations(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS user_checklists (
  id INT AUTO_INCREMENT PRIMARY KEY,
  case_id INT NULL,
  user_id INT NULL,
  session_token VARCHAR(100) NOT NULL,
  scheme_id INT NOT NULL,
  document_id INT NULL,
  document_name VARCHAR(140) NOT NULL,
  status VARCHAR(30) NOT NULL DEFAULT 'missing',
  notes TEXT NULL,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_chk_case FOREIGN KEY (case_id) REFERENCES service_cases(id) ON DELETE CASCADE,
  CONSTRAINT fk_chk_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_chk_scheme FOREIGN KEY (scheme_id) REFERENCES government_schemes(id) ON DELETE CASCADE,
  CONSTRAINT fk_chk_doc FOREIGN KEY (document_id) REFERENCES required_documents(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS saved_schemes (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  scheme_id INT NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_user_scheme (user_id, scheme_id),
  CONSTRAINT fk_saved_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_saved_scheme FOREIGN KEY (scheme_id) REFERENCES government_schemes(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS notifications (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  scheme_id INT NULL,
  notif_type VARCHAR(40) NOT NULL,
  title VARCHAR(160) NOT NULL,
  message TEXT NOT NULL,
  is_read BOOLEAN NOT NULL DEFAULT FALSE,
  is_verified BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_notif_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_notif_scheme FOREIGN KEY (scheme_id) REFERENCES government_schemes(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS user_feedback (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NULL,
  session_token VARCHAR(100) NULL,
  conversation_id INT NULL,
  message_id INT NULL,
  scheme_id INT NULL,
  feedback_type VARCHAR(40) NOT NULL DEFAULT 'rating',
  rating INT NULL,
  contact_info VARCHAR(160) NULL,
  comment TEXT NOT NULL,
  status VARCHAR(30) NOT NULL DEFAULT 'open',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_fb_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
  CONSTRAINT fk_fb_conv FOREIGN KEY (conversation_id) REFERENCES chat_conversations(id) ON DELETE SET NULL,
  CONSTRAINT fk_fb_msg FOREIGN KEY (message_id) REFERENCES conversation_messages(id) ON DELETE SET NULL,
  CONSTRAINT fk_fb_scheme FOREIGN KEY (scheme_id) REFERENCES government_schemes(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS audit_logs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  actor_user_id INT NULL,
  actor_role VARCHAR(30) NOT NULL DEFAULT 'system',
  action VARCHAR(80) NOT NULL,
  entity_type VARCHAR(60) NOT NULL,
  entity_id VARCHAR(60) NULL,
  details_json TEXT NOT NULL,
  ip_address VARCHAR(60) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_audit_action (action),
  CONSTRAINT fk_audit_user FOREIGN KEY (actor_user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS supported_languages (
  id INT AUTO_INCREMENT PRIMARY KEY,
  code VARCHAR(10) NOT NULL UNIQUE,
  name VARCHAR(60) NOT NULL,
  native_name VARCHAR(60) NOT NULL,
  voice_locale VARCHAR(20) NOT NULL,
  is_enabled BOOLEAN NOT NULL DEFAULT TRUE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS system_error_logs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  endpoint VARCHAR(160) NOT NULL,
  severity VARCHAR(20) NOT NULL DEFAULT 'warning',
  message TEXT NOT NULL,
  resolved BOOLEAN NOT NULL DEFAULT FALSE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS support_tickets (
  id INT AUTO_INCREMENT PRIMARY KEY,
  ticket_code VARCHAR(40) NOT NULL UNIQUE,
  user_id INT NULL,
  session_token VARCHAR(100) NOT NULL,
  scheme_id INT NULL,
  contact_info VARCHAR(160) NOT NULL,
  subject VARCHAR(200) NOT NULL DEFAULT 'Citizen Assistance Request',
  description TEXT NOT NULL,
  status VARCHAR(30) NOT NULL DEFAULT 'open',
  admin_notes TEXT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_ticket_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
  CONSTRAINT fk_ticket_scheme FOREIGN KEY (scheme_id) REFERENCES government_schemes(id) ON DELETE SET NULL
) ENGINE=InnoDB;
