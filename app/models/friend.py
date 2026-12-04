from dataclasses import dataclass

@dataclass
class Friend:
    nickname: str
    emotional_support: int
    trust: int
    reliability: int
    reciprocity: int
    quality_time: int

    def __post_init__(self):
        ratings = [
            self.emotional_support,
            self.trust,
            self.reliability,
            self.reciprocity,
            self.quality_time,
        ]

        for rating in ratings:
            if type(rating) is not int or not 1 <= rating <= 5:
                raise ValueError(
                    "All ratings must be integers between 1 and 5."
                )

    def calculate_score(self):
        ratings = [
            self.emotional_support,
            self.trust,
            self.reliability,
            self.reciprocity,
            self.quality_time,
        ]

        return sum(ratings) / len(ratings)
