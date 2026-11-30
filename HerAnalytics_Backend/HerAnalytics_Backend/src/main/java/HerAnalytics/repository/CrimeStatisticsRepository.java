
package HerAnalytics.repository;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import HerAnalytics.entity.CrimeStatistics;

@Repository
public interface CrimeStatisticsRepository
        extends JpaRepository<CrimeStatistics, Long> {
}
