from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


# 1. Users
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(180), unique=True, nullable=False, index=True)
    phone_encrypted = Column(Text, nullable=True)
    password_hash = Column(String(255), nullable=False)
    preferred_language = Column(String(10), default="en", nullable=False)
    state = Column(String(80), nullable=True)
    district = Column(String(80), nullable=True)
    occupation = Column(String(80), nullable=True)
    education_level = Column(String(80), nullable=True)
    age_group = Column(String(40), nullable=True)
    income_category_encrypted = Column(Text, nullable=True)
    consent_given = Column(Boolean, default=False, nullable=False)
    consent_timestamp = Column(DateTime(timezone=True), nullable=True)
    accessibility_prefs_json = Column(Text, default="{}")
    role = Column(String(20), default="citizen", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    admin_profile = relationship("Administrator", back_populates="user", uselist=False, cascade="all, delete-orphan")
    conversations = relationship("ChatConversation", back_populates="user", cascade="all, delete-orphan")
    service_cases = relationship("ServiceCase", back_populates="user", cascade="all, delete-orphan")
    saved_schemes = relationship("SavedScheme", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    feedback_items = relationship("UserFeedback", back_populates="user", cascade="all, delete-orphan")


# 2. Administrators
class Administrator(Base):
    __tablename__ = "administrators"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    department = Column(String(120), default="Digital Citizen Services", nullable=False)
    admin_level = Column(String(40), default="verifier", nullable=False)
    can_approve_sources = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="admin_profile")


# 4. Scheme Categories
class SchemeCategory(Base):
    __tablename__ = "scheme_categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    icon = Column(String(40), default="shield", nullable=False)
    display_order = Column(Integer, default=0, nullable=False)

    schemes = relationship("GovernmentScheme", back_populates="category")


# 7. Approved Information Sources
class ApprovedInformationSource(Base):
    __tablename__ = "approved_information_sources"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    source_type = Column(String(50), default="official_portal", nullable=False)
    publisher = Column(String(160), nullable=False)
    source_url = Column(String(500), nullable=True)
    document_path = Column(String(500), nullable=True)
    extracted_text = Column(Text, nullable=True)
    approval_status = Column(String(20), default="pending", nullable=False, index=True)  # pending, approved, rejected
    approved_by = Column(Integer, ForeignKey("administrators.id", ondelete="SET NULL"), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    is_sample_demo = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    schemes = relationship("GovernmentScheme", back_populates="source")


# 3. Government Schemes
class GovernmentScheme(Base):
    __tablename__ = "government_schemes"

    id = Column(Integer, primary_key=True, index=True)
    scheme_code = Column(String(40), unique=True, nullable=False, index=True)
    title = Column(String(200), nullable=False, index=True)
    slug = Column(String(200), unique=True, nullable=False, index=True)
    category_id = Column(Integer, ForeignKey("scheme_categories.id", ondelete="RESTRICT"), nullable=False, index=True)
    state = Column(String(80), default="All India", nullable=False, index=True)
    target_audience = Column(String(120), nullable=False, index=True)
    description = Column(Text, nullable=False)
    benefits = Column(Text, nullable=False)
    application_procedure = Column(Text, nullable=False)
    preparation_instructions = Column(Text, nullable=False)
    important_instructions = Column(Text, nullable=False)
    official_url = Column(String(500), nullable=False)
    deadline_info = Column(String(160), default="Check official portal for active cycle", nullable=False)
    deadline_verified = Column(Boolean, default=False, nullable=False)
    source_id = Column(Integer, ForeignKey("approved_information_sources.id", ondelete="RESTRICT"), nullable=False)
    last_verified_date = Column(String(40), nullable=False)
    verification_status = Column(String(20), default="pending", nullable=False, index=True)  # pending, approved, rejected
    is_sample_demo = Column(Boolean, default=True, nullable=False)
    popularity_score = Column(Integer, default=50, nullable=False)
    keywords = Column(Text, default="", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    category = relationship("SchemeCategory", back_populates="schemes")
    source = relationship("ApprovedInformationSource", back_populates="schemes")
    criteria = relationship("EligibilityCriterion", back_populates="scheme", cascade="all, delete-orphan")
    required_documents = relationship("RequiredDocument", back_populates="scheme", cascade="all, delete-orphan")
    saved_by = relationship("SavedScheme", back_populates="scheme", cascade="all, delete-orphan")


# 5. Eligibility Criteria
class EligibilityCriterion(Base):
    __tablename__ = "eligibility_criteria"

    id = Column(Integer, primary_key=True, index=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    field_name = Column(String(60), nullable=False)
    label = Column(String(120), nullable=False)
    operator = Column(String(20), default="in", nullable=False)  # eq, in, lte, gte, bool, any
    expected_value = Column(String(300), nullable=False)
    question_prompt = Column(String(255), nullable=False)
    options_json = Column(Text, default="[]", nullable=False)
    is_required = Column(Boolean, default=True, nullable=False)
    explanation = Column(Text, nullable=False)

    scheme = relationship("GovernmentScheme", back_populates="criteria")


# 6. Required Documents
class RequiredDocument(Base):
    __tablename__ = "required_documents"

    id = Column(Integer, primary_key=True, index=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    document_name = Column(String(140), nullable=False)
    is_mandatory = Column(Boolean, default=True, nullable=False)
    why_required = Column(Text, nullable=False)
    what_it_is = Column(Text, nullable=False)
    preparation_tip = Column(Text, nullable=False)
    needs_verification = Column(Boolean, default=False, nullable=False)

    scheme = relationship("GovernmentScheme", back_populates="required_documents")


# 8. Chat Conversations
class ChatConversation(Base):
    __tablename__ = "chat_conversations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    session_token = Column(String(100), nullable=False, index=True)
    title = Column(String(200), default="Citizen Service Consultation", nullable=False)
    current_language = Column(String(10), default="en", nullable=False)
    active_scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="SET NULL"), nullable=True)
    context_json = Column(Text, default="{}", nullable=False)
    status = Column(String(30), default="active", nullable=False)  # active, completed
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="conversations")
    messages = relationship("ConversationMessage", back_populates="conversation", cascade="all, delete-orphan", order_by="ConversationMessage.id")


# 9. Conversation Messages
class ConversationMessage(Base):
    __tablename__ = "conversation_messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("chat_conversations.id", ondelete="CASCADE"), nullable=False, index=True)
    sender = Column(String(20), nullable=False)  # user, assistant, system
    language = Column(String(10), default="en", nullable=False)
    original_text = Column(Text, nullable=False)
    transcript_confidence = Column(Float, nullable=True)
    was_corrected = Column(Boolean, default=False, nullable=False)
    intent = Column(String(60), nullable=True)
    sources_json = Column(Text, default="[]", nullable=False)
    follow_up_field = Column(String(60), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    conversation = relationship("ChatConversation", back_populates="messages")


# 10. Service Cases
class ServiceCase(Base):
    __tablename__ = "service_cases"

    id = Column(Integer, primary_key=True, index=True)
    case_reference = Column(String(40), unique=True, nullable=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    session_token = Column(String(100), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="CASCADE"), nullable=False)
    conversation_id = Column(Integer, ForeignKey("chat_conversations.id", ondelete="SET NULL"), nullable=True)
    collected_profile_json = Column(Text, default="{}", nullable=False)
    eligibility_status = Column(String(40), default="more_information_required", nullable=False)
    matched_criteria_json = Column(Text, default="[]", nullable=False)
    unverified_criteria_json = Column(Text, default="[]", nullable=False)
    missing_fields_json = Column(Text, default="[]", nullable=False)
    recommended_action = Column(Text, nullable=False)
    pdf_report_path = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="service_cases")
    scheme = relationship("GovernmentScheme")
    checklist_items = relationship("UserChecklist", back_populates="service_case", cascade="all, delete-orphan")


# 11. User Checklists
class UserChecklist(Base):
    __tablename__ = "user_checklists"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(Integer, ForeignKey("service_cases.id", ondelete="CASCADE"), nullable=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    session_token = Column(String(100), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    document_id = Column(Integer, ForeignKey("required_documents.id", ondelete="SET NULL"), nullable=True)
    document_name = Column(String(140), nullable=False)
    status = Column(String(30), default="missing", nullable=False)  # available, missing, needs_verification
    notes = Column(Text, nullable=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    service_case = relationship("ServiceCase", back_populates="checklist_items")
    document = relationship("RequiredDocument")


# 12. Saved Schemes
class SavedScheme(Base):
    __tablename__ = "saved_schemes"
    __table_args__ = (UniqueConstraint("user_id", "scheme_id", name="uq_user_scheme"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="saved_schemes")
    scheme = relationship("GovernmentScheme", back_populates="saved_by")


# 13. Notifications
class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="SET NULL"), nullable=True)
    notif_type = Column(String(40), nullable=False)  # scheme_update, verified_deadline, incomplete_checklist, case_update
    title = Column(String(160), nullable=False)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False, nullable=False)
    is_verified = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="notifications")


# 14. User Feedback (ratings, incorrect info reports, human assistance requests)
class UserFeedback(Base):
    __tablename__ = "user_feedback"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    session_token = Column(String(100), nullable=True)
    conversation_id = Column(Integer, ForeignKey("chat_conversations.id", ondelete="SET NULL"), nullable=True)
    message_id = Column(Integer, ForeignKey("conversation_messages.id", ondelete="SET NULL"), nullable=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="SET NULL"), nullable=True)
    feedback_type = Column(String(40), default="rating", nullable=False)  # rating, incorrect_info, human_assistance, general
    rating = Column(Integer, nullable=True)
    contact_info = Column(String(160), nullable=True)
    comment = Column(Text, nullable=False)
    status = Column(String(30), default="open", nullable=False)  # open, reviewed, resolved
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="feedback_items")


# 15. Audit Logs
class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    actor_user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    actor_role = Column(String(30), default="system", nullable=False)
    action = Column(String(80), nullable=False, index=True)
    entity_type = Column(String(60), nullable=False)
    entity_id = Column(String(60), nullable=True)
    details_json = Column(Text, default="{}", nullable=False)
    ip_address = Column(String(60), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


# Supporting configuration & observability tables for Admin Dashboard
class SupportedLanguage(Base):
    __tablename__ = "supported_languages"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(10), unique=True, nullable=False)
    name = Column(String(60), nullable=False)
    native_name = Column(String(60), nullable=False)
    voice_locale = Column(String(20), nullable=False)
    is_enabled = Column(Boolean, default=True, nullable=False)


class SystemErrorLog(Base):
    __tablename__ = "system_error_logs"

    id = Column(Integer, primary_key=True, index=True)
    endpoint = Column(String(160), nullable=False)
    severity = Column(String(20), default="warning", nullable=False)
    message = Column(Text, nullable=False)
    resolved = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


# 16. Support Tickets (Human Assistance Ticket Tracking)
class SupportTicket(Base):
    __tablename__ = "support_tickets"

    id = Column(Integer, primary_key=True, index=True)
    ticket_code = Column(String(40), unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    session_token = Column(String(100), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("government_schemes.id", ondelete="SET NULL"), nullable=True)
    contact_info = Column(String(160), nullable=False)
    subject = Column(String(200), default="Citizen Assistance Request", nullable=False)
    description = Column(Text, nullable=False)
    status = Column(String(30), default="open", nullable=False)  # open, in_progress, resolved
    admin_notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
