#!/bin/bash

# Sentiment Data Service - API Test Script
# Base URL
BASE_URL="http://localhost:8082"

echo "=========================================="
echo "Sentiment Data Service - API Collection"
echo "=========================================="
echo ""

# Function to print section header
print_section() {
    echo ""
    echo "--- $1 ---"
}

# Function to make API call and format output
call_api() {
    echo "🔹 $1"
    echo "Request: $2"
    response=$(curl -s -w "\nHTTP_STATUS:%{http_code}" $2)
    http_status=$(echo "$response" | grep "HTTP_STATUS" | cut -d: -f2)
    body=$(echo "$response" | sed '/HTTP_STATUS/d')
    
    if [ "$http_status" = "200" ]; then
        echo "$body" | python3 -m json.tool 2>/dev/null || echo "$body"
        echo "✅ Status: $http_status"
    else
        echo "$body"
        echo "⚠️  Status: $http_status"
    fi
    echo ""
}

# 1. Health & Status APIs
print_section "Health & Status APIs"

call_api "Health Check" "GET $BASE_URL/api/health"
call_api "Hello Endpoint" "GET $BASE_URL/api/hello"

# 2. Pipeline APIs
print_section "Pipeline APIs"

call_api "Pipeline Status" "GET $BASE_URL/api/pipeline/status"
call_api "Statistics" "GET $BASE_URL/api/pipeline/statistics"

# 3. Sentiment Data APIs
print_section "Sentiment Data APIs"

call_api "Get Sentiments (Page 0, Size 5)" "GET $BASE_URL/api/pipeline/sentiments?page=0&size=5"
call_api "Get Recent Sentiments (Limit 5)" "GET $BASE_URL/api/pipeline/sentiments/recent?limit=5"
call_api "Get Positive Sentiments" "GET $BASE_URL/api/pipeline/sentiments?sentimentLabel=POSITIVE&size=3"
call_api "Get Negative Sentiments" "GET $BASE_URL/api/pipeline/sentiments?sentimentLabel=NEGATIVE&size=3"
call_api "Get Neutral Sentiments" "GET $BASE_URL/api/pipeline/sentiments?sentimentLabel=NEUTRAL&size=3"

# 4. Pipeline Run
print_section "Pipeline Operations"

echo "🔹 Run Pipeline (Test with 10 records)"
echo "Request: POST $BASE_URL/api/pipeline/run"
echo "Body: {\"kaggleDataset\": \"yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil\", \"limitRecords\": 10, \"performSentimentAnalysis\": true}"
response=$(curl -s -X POST "$BASE_URL/api/pipeline/run" \
  -H "Content-Type: application/json" \
  -d '{"kaggleDataset": "yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil", "limitRecords": 10, "performSentimentAnalysis": true}' \
  -w "\nHTTP_STATUS:%{http_code}")
http_status=$(echo "$response" | grep "HTTP_STATUS" | cut -d: -f2)
body=$(echo "$response" | sed '/HTTP_STATUS/d')

if [ "$http_status" = "200" ]; then
    echo "$body" | python3 -m json.tool 2>/dev/null || echo "$body"
    echo "✅ Status: $http_status"
else
    echo "$body"
    echo "⚠️  Status: $http_status"
fi

echo ""
echo "=========================================="
echo "API Collection Test Complete!"
echo "=========================================="

