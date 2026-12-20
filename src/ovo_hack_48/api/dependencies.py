from fastapi import Request

from ovo_hack_48.matching.data_loader import MatchingData


def get_matching_data(request: Request) -> MatchingData:
    """Retrieve the shared matching dataset."""

    return request.app.state.matching_data