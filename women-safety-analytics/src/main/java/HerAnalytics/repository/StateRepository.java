
package HerAnalytics.repository;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import HerAnalytics.entity.State;

@Repository
public interface StateRepository extends JpaRepository<State, Integer> {
}
