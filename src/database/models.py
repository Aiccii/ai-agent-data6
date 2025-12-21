"""SQLAlchemy models for meal planning database"""

from datetime import datetime
from typing import List, Optional
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Float,
    Boolean,
    DateTime,
    Text,
    JSON,
    ForeignKey,
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from sqlalchemy.dialects.postgresql import ARRAY

Base = declarative_base()


class Recipe(Base):
    """Recipe model for storing meal recipes"""

    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False, unique=True, index=True)
    ingredients = Column(JSON, nullable=False, default=list)
    calories = Column(Integer, nullable=False, default=0)
    protein = Column(Float, nullable=False, default=0)
    carbs = Column(Float, nullable=False, default=0)
    fat = Column(Float, nullable=False, default=0)
    cost = Column(Float, nullable=False, default=0)
    prep_time = Column(Integer, nullable=False, default=30)
    tags = Column(String(500), nullable=True)
    meal_type = Column(String(50), nullable=False, default="dinner")  # breakfast, lunch, dinner
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        """Convert recipe to dictionary"""
        return {
            "id": self.id,
            "name": self.name,
            "ingredients": self.ingredients,
            "calories": self.calories,
            "protein": self.protein,
            "carbs": self.carbs,
            "fat": self.fat,
            "cost": self.cost,
            "prep_time": self.prep_time,
            "tags": self.tags,
            "meal_type": self.meal_type,
        }


class UserProfile(Base):
    """User profile model for storing user preferences"""

    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(String(100), nullable=False, unique=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    calories_target = Column(Integer, nullable=False, default=2000)
    protein_min = Column(Integer, nullable=False, default=50)
    carbs_max = Column(Integer, nullable=True)
    fat_max = Column(Integer, nullable=True)
    budget_weekly = Column(Float, nullable=False, default=50.0)
    dietary_restrictions = Column(JSON, nullable=False, default=list)
    allergies = Column(JSON, nullable=False, default=list)
    max_prep_time = Column(Integer, nullable=True, default=30)
    household_size = Column(Integer, nullable=False, default=1)
    meals_per_day = Column(Integer, nullable=False, default=3)
    goals = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship to meal plans
    meal_plans = relationship("MealPlan", back_populates="user_profile")

    def to_dict(self):
        """Convert profile to dictionary"""
        return {
            "id": self.profile_id,
            "name": self.name,
            "description": self.description,
            "calories_target": self.calories_target,
            "protein_min": self.protein_min,
            "carbs_max": self.carbs_max,
            "fat_max": self.fat_max,
            "budget_weekly": self.budget_weekly,
            "dietary_restrictions": self.dietary_restrictions,
            "allergies": self.allergies,
            "max_prep_time": self.max_prep_time,
            "household_size": self.household_size,
            "meals_per_day": self.meals_per_day,
            "goals": self.goals,
        }


class Ingredient(Base):
    """Ingredient model for storing ingredient prices"""

    __tablename__ = "ingredients"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False, unique=True, index=True)
    category = Column(String(100), nullable=False, default="other")
    price_per_gram = Column(Float, nullable=False, default=0.01)
    typical_serving_grams = Column(Float, nullable=False, default=100)
    unit = Column(String(50), nullable=True, default="g")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        """Convert ingredient to dictionary"""
        return {
            "name": self.name,
            "category": self.category,
            "price_per_gram": self.price_per_gram,
            "typical_serving_grams": self.typical_serving_grams,
            "unit": self.unit,
        }


class MealPlan(Base):
    """Meal plan model for storing generated meal plans"""

    __tablename__ = "meal_plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_profile_id = Column(Integer, ForeignKey("user_profiles.id"), nullable=True)
    weekly_plan = Column(JSON, nullable=False, default=dict)
    shopping_list = Column(JSON, nullable=False, default=list)
    shopping_total = Column(Float, nullable=False, default=0)
    selected_meals = Column(JSON, nullable=False, default=list)
    nutrition_analysis = Column(JSON, nullable=True)
    budget_analysis = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship to user profile
    user_profile = relationship("UserProfile", back_populates="meal_plans")

    def to_dict(self):
        """Convert meal plan to dictionary"""
        return {
            "id": self.id,
            "weekly_plan": self.weekly_plan,
            "shopping_list": self.shopping_list,
            "shopping_total": self.shopping_total,
            "selected_meals": self.selected_meals,
            "nutrition_analysis": self.nutrition_analysis,
            "budget_analysis": self.budget_analysis,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class AgentThought(Base):
    """Model for storing agent thought processes"""

    __tablename__ = "agent_thoughts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(100), nullable=False, index=True)
    agent_name = Column(String(100), nullable=False)
    step = Column(Integer, nullable=False, default=0)
    thought_type = Column(String(50), nullable=False)  # thinking, action, observation, result
    content = Column(Text, nullable=False)
    extra_data = Column(JSON, nullable=True)  # renamed from 'metadata' (reserved in SQLAlchemy)
    created_at = Column(DateTime, default=datetime.utcnow)

    def to_dict(self):
        """Convert thought to dictionary"""
        return {
            "id": self.id,
            "session_id": self.session_id,
            "agent_name": self.agent_name,
            "step": self.step,
            "thought_type": self.thought_type,
            "content": self.content,
            "metadata": self.extra_data,  # return as 'metadata' for API compatibility
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


def get_engine(database_url: str):
    """Create database engine"""
    return create_engine(database_url, pool_pre_ping=True)


def get_session_factory(engine):
    """Create session factory"""
    return sessionmaker(bind=engine)


def init_db(database_url: str):
    """Initialize database and create all tables"""
    engine = get_engine(database_url)
    Base.metadata.create_all(engine)
    return engine
