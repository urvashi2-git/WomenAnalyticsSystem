
package HerAnalytics.repository;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import HerAnalytics.entity.IncidentReport;

@Repository
public interface IncidentReportRepository
        extends JpaRepository<IncidentReport, Long> {
}
