from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean, UniqueConstraint
from sqlalchemy.orm import relationship, Mapped, declarative_base
from datetime import datetime

Base = declarative_base()


class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = Column(Integer, primary_key=True)
    user_name: Mapped[str] = Column(String(50), unique=True, nullable=False)
    password: Mapped[str] = Column(String(255), nullable=False)

    surveys: Mapped[list['Survey']] = relationship('Survey', back_populates='user')
    votes: Mapped[list['Vote']] = relationship('Vote', back_populates='user')


class Survey(Base):
    __tablename__ = 'surveys'

    id: Mapped[int] = Column(Integer, primary_key=True)
    title: Mapped[str] = Column(String(100), nullable=False)
    description: Mapped[str] = Column(String(255))
    created_by: Mapped[int] = Column(Integer, ForeignKey('users.id'))
    created_at: Mapped[datetime] = Column(DateTime, default=datetime.utcnow)
    is_anonymous: Mapped[bool] = Column(Boolean, default=False)

    user: Mapped['User'] = relationship('User', back_populates='surveys')
    options: Mapped[list['Option']] = relationship('Option', back_populates='survey')
    votes: Mapped[list['Vote']] = relationship('Vote', back_populates='survey')


class Option(Base):
    __tablename__ = 'options'

    id: Mapped[int] = Column(Integer, primary_key=True)
    description: Mapped[str] = Column(String(255), nullable=False)
    survey_id: Mapped[int] = Column(Integer, ForeignKey('surveys.id'))

    survey: Mapped['Survey'] = relationship('Survey', back_populates='options')
    vote_options: Mapped[list['VoteOption']] = relationship('VoteOption', back_populates='option')


class Vote(Base):
    __tablename__ = 'votes'
    __table_args__ = (
        UniqueConstraint('survey_id', 'user_id', name='uq_survey_user'),
        UniqueConstraint('survey_id', 'voter_ip', name='uq_survey_voter_ip'),
    )

    id: Mapped[int] = Column(Integer, primary_key=True)
    survey_id: Mapped[int] = Column(Integer, ForeignKey('surveys.id'))
    user_id: Mapped[int] = Column(Integer, ForeignKey('users.id'), nullable=True)
    voter_ip: Mapped[str] = Column(String(50), nullable=True)

    survey: Mapped['Survey'] = relationship('Survey', back_populates='votes')
    user: Mapped['User'] = relationship('User', back_populates='votes')
    vote_options: Mapped[list['VoteOption']] = relationship('VoteOption', back_populates='vote')


class VoteOption(Base):
    __tablename__ = 'vote_options'

    id: Mapped[int] = Column(Integer, primary_key=True)
    vote_id: Mapped[int] = Column(Integer, ForeignKey('votes.id'))
    option_id: Mapped[int] = Column(Integer, ForeignKey('options.id'))

    vote: Mapped['Vote'] = relationship('Vote', back_populates='vote_options')
    option: Mapped['Option'] = relationship('Option', back_populates='vote_options')
