import java.io.BufferedReader;
import java.io.FileReader;
import java.io.IOException;

public class Main {
    public static void main(String[] args) {
        if (args.length < 1) {
            System.err.println("Usage: java Main <logfile>");
            System.exit(2);
        }

        int validLines = 0;
        try (BufferedReader reader = new BufferedReader(new FileReader(args[0]))) {
            String line;
            while ((line = reader.readLine()) != null) {
                if (line.contains("INFO") || line.contains("WARN") || line.contains("ERROR")) {
                    validLines++;
                }
            }
        } catch (IOException ex) {
            System.err.println("Cannot open file: " + args[0]);
            System.exit(2);
        }

        System.out.println("valid_lines=" + validLines);
    }
}
