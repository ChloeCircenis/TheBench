from statistics import mean


class FriendshipAnalytics:

    PILLARS = (
        "emotional_support",
        "trust",
        "reliability",
        "reciprocity",
        "quality_time",
    )

    def calculate(self, friends):

        if not friends:
            return {
                "total_friends": 0,
                "average_score": None,
                "pillar_averages": {
                    pillar: None for pillar in self.PILLARS
                },
                "strongest_friends": {
                    pillar: [] for pillar in self.PILLARS
                },
                "strongest_pillars": [],
                "weakest_pillars": [],
            }

        averages = self._pillar_averages(friends)

        return {
            "total_friends": len(friends),

            "average_score": round(
                mean(f.calculate_score() for f in friends), 2
            ),

            "pillar_averages": {
                pillar: round(score, 2)
                for pillar, score in averages.items()
            },

            "strongest_friends": self._strongest_friends(
                friends
            ),

            "strongest_pillars": [
                pillar for pillar, score in averages.items()
                if score == max(averages.values())
            ],

            "weakest_pillars": [
                pillar for pillar, score in averages.items()
                if score == min(averages.values())
            ],
        }

    def _pillar_averages(self, friends):
        return {
            pillar: mean(
                getattr(friend, pillar) for friend in friends
            )
            for pillar in self.PILLARS
        }

    def _strongest_friends(self, friends):
        result = {}

        for pillar in self.PILLARS:

            highest = max(
                getattr(friend, pillar) for friend in friends
            )

            result[pillar] = [
                friend.nickname
                for friend in friends
                if getattr(friend, pillar) == highest
            ]

        return result
