# =============================================
# Multi-stage Dockerfile for authservice
# =============================================
# Builds the Spring Boot application using Maven, then
# copies the fat jar into a lightweight JRE runtime image.
#
# Build command:
#   docker build -t authservice:latest .
#
# Run locally:
#   docker run -p 8080:8080 authservice:latest
# =============================================

# ---------- Stage 1: Build ----------
# Use Maven with JDK 17 to avoid relying on wrapper files in build context
FROM maven:3.9.6-eclipse-temurin-17 AS builder

WORKDIR /workspace

# Copy pom first for dependency caching
COPY pom.xml pom.xml

# Download dependencies (layer cached)
RUN mvn -B -e -V dependency:go-offline

# Copy the remainder of the source code
COPY src src

# Build the application (skip tests to reduce build time)
RUN mvn -B clean package -DskipTests

# ---------- Stage 2: Runtime ----------
FROM eclipse-temurin:17-jdk-jammy

WORKDIR /app

# Copy the fat jar from the builder stage
COPY --from=builder /workspace/target/*.jar app.jar

EXPOSE 8080

ENTRYPOINT ["java","-jar","/app/app.jar"]
