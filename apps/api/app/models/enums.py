import enum


class GradeLevel(str, enum.Enum):
    junior = "junior"
    senior = "senior"


class GradeEligibility(str, enum.Enum):
    junior = "junior"
    senior = "senior"
    both = "both"
    unknown = "unknown"


class ApplicationStatus(str, enum.Enum):
    prepared = "prepared"
    submitted = "submitted"
