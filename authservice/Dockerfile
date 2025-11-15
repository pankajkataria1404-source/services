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
FROM eclipse-temurin:17-jdk-jammy AS builder

WORKDIR /workspace

# Copy Maven wrapper and project files first (for better caching)
COPY mvnw .
COPY .mvn .mvn
COPY pom.xml pom.xml

# Download dependencies (layer cached)
RUN chmod +x mvnw && ./mvnw dependency:go-offline

# Copy the remainder of the source code
COPY src src

# Build the application (skip tests to reduce build time)
RUN ./mvnw clean package -DskipTests

# ---------- Stage 2: Runtime ----------
FROM eclipse-temurin:17-jdk-jammy

WORKDIR /app

# Copy the fat jar from the builder stage
COPY --from=builder /workspace/target/*.jar app.jar

EXPOSE 8080

ENTRYPOINT ["java","-jar","/app/app.jar"]
