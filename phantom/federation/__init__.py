"""Federated query protocol and aggregation."""

from phantom.federation.aggregator import ResultAggregator
from phantom.federation.protocol import FederatedQueryProtocol

__all__ = ["FederatedQueryProtocol", "ResultAggregator"]
