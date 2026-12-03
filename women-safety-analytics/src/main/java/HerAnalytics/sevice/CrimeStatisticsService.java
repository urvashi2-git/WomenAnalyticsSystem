
package HerAnalytics.sevice;

import java.util.List;
import java.util.Optional;

import org.springframework.stereotype.Service;

import HerAnalytics.entity.CrimeStatistics;
import HerAnalytics.entity.State;
import HerAnalytics.entity.CrimeCategory;

import HerAnalytics.repository.CrimeStatisticsRepository;
import HerAnalytics.repository.StateRepository;
import HerAnalytics.repository.CrimeCategoryRepository;

import HerAnalytics.dto.DashboardStatisticDTO;

@Service
public class CrimeStatisticsService {

    private final CrimeStatisticsRepository repository;
    private final StateRepository stateRepository;
    private final CrimeCategoryRepository categoryRepository;

    public CrimeStatisticsService(
            CrimeStatisticsRepository repository,
            StateRepository stateRepository,
            CrimeCategoryRepository categoryRepository) {

        this.repository = repository;
        this.stateRepository = stateRepository;
        this.categoryRepository = categoryRepository;
    }

    // Get all crime statistics
    public List<CrimeStatistics> getAllStatistics() {
        return repository.findAll();
    }

    // Get statistics by ID
    public Optional<CrimeStatistics> getStatisticsById(Long id) {
        return repository.findById(id);
    }

    // Add statistics
    public CrimeStatistics saveStatistics(CrimeStatistics statistics) {
        return repository.save(statistics);
    }

    // Delete statistics
    public void deleteStatistics(Long id) {
        repository.deleteById(id);
    }

    // Get combined data for dashboard
    public List<DashboardStatisticDTO> getDashboardStatistics() {

        return repository.findAll().stream().map(statistic -> {

            State state = stateRepository
                    .findById(statistic.getStateId())
                    .orElse(null);

            CrimeCategory category = categoryRepository
                    .findById(statistic.getCategoryId())
                    .orElse(null);

            DashboardStatisticDTO dto = new DashboardStatisticDTO();

            dto.setState(
                    state != null ? state.getStateName() : "Unknown"
            );

            dto.setCategory(
                    category != null ? category.getCategoryName() : "Unknown"
            );

            dto.setYear(statistic.getCrimeYear());

            dto.setCases(statistic.getCasesReported());

            return dto;

        }).toList();
    }
}
