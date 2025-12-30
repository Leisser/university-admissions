"""
Main GraphQL Schema for Academics API
"""
import graphene

from .graphql_queries import Query
from .graphql_mutations import Mutation


# =============================================================================
# MAIN SCHEMA
# =============================================================================

schema = graphene.Schema(
    query=Query,
    mutation=Mutation,
)

