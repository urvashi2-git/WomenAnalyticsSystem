
package HerAnalytics.repository;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import HerAnalytics.entity.CrimeCategory;

@Repository
public interface CrimeCategoryRepository
        extends JpaRepository<CrimeCategory, Integer> {
}
