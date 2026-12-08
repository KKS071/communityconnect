# Approved base and pgJDBC dependency; downloaded bytes are verified during build.
FROM liquibase/liquibase:5.0.4
ADD --checksum=sha256:9776fca62dfc84f312d5c1aff9791f6f3cf56d518a8eca4a3a8dca7a95ef8881 --chown=liquibase:liquibase https://jdbc.postgresql.org/download/postgresql-42.7.15.jar /liquibase/lib/postgresql-42.7.15.jar
