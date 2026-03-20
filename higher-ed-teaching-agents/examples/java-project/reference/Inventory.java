import java.util.*;
import java.util.stream.Collectors;

public class Inventory {
    private final List<Product> products = new ArrayList<>();

    public void add(Product p) { products.add(p); }

    public boolean removeById(String id) {
        return products.removeIf(p -> p.getId().equals(id));
    }

    public List<Product> searchByName(String needle) {
        return products.stream()
            .filter(p -> p.getName().toLowerCase().contains(needle.toLowerCase()))
            .collect(Collectors.toList());
    }

    public List<Product> sortedByName() {
        return products.stream()
            .sorted(Comparator.comparing(Product::getName))
            .collect(Collectors.toList());
    }

    public double totalValue() {
        return products.stream().mapToDouble(Product::totalValue).sum();
    }
}
