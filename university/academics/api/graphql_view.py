"""
Custom GraphQL view with modern GraphiQL interface
"""
from django.http import HttpResponse
from django.views import View
from graphene_django.views import GraphQLView as BaseGraphQLView
import json


class CustomGraphQLView(BaseGraphQLView):
    """
    Custom GraphQL view that serves a modern GraphiQL interface
    """

    def get(self, request, *args, **kwargs):
        # Check if browser is requesting HTML
        if 'text/html' in request.META.get('HTTP_ACCEPT', ''):
            return HttpResponse(self.get_graphiql_html())
        # Otherwise, handle as normal GraphQL GET request
        return super().get(request, *args, **kwargs)

    def get_graphiql_html(self):
        return """<!DOCTYPE html>
<html>
<head>
    <title>GraphQL API - University Management System</title>
    <style>
        body {
            height: 100%;
            margin: 0;
            width: 100%;
            overflow: hidden;
        }
        #graphiql {
            height: 100vh;
        }
    </style>
    <link rel="stylesheet" href="https://unpkg.com/graphiql@2/graphiql.min.css" />
</head>
<body>
    <div id="graphiql">Loading GraphiQL...</div>
    <script crossorigin src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
    <script crossorigin src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
    <script src="https://unpkg.com/graphiql@2/graphiql.min.js"></script>
    <script>
        const fetcher = GraphiQL.createFetcher({
            url: '/graphql/',
        });

        const root = ReactDOM.createRoot(document.getElementById('graphiql'));
        root.render(
            React.createElement(GraphiQL, {
                fetcher: fetcher,
                defaultQuery: '# Welcome to University Management System GraphQL API\\n# Try this query:\\n\\n{\\n  allSchools {\\n    id\\n    name\\n    code\\n  }\\n}',
            })
        );
    </script>
</body>
</html>"""

