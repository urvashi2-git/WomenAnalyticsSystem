
package HerAnalytics.sevice;

import java.util.List;
import java.util.Optional;

import org.springframework.stereotype.Service;

import HerAnalytics.entity.CrimeStatistics;
import HerAnalytics.repository.CrimeStatisticsRepository;

@Service
public class CrimeStatisticsService {

    private final CrimeStatisticsRepository repository;

    public CrimeStatisticsService(CrimeStatisticsRepository repository) {
        this.repository = repository;
    }

    public List<CrimeStatistics> getAllStatistics() {
        return repository.findAll();
    }

    public Optional<CrimeStatistics> getStatisticsById(Long id) {
        return repository.findById(id);
    }

    public CrimeStatistics saveStatistics(CrimeStatistics statistics) {
        return repository.save(statistics);
    }

    public void deleteStatistics(Long id) {
        repository.deleteById(id);
    }
}
