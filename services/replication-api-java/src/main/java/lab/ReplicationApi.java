package lab;

/** Spring Boot entry is not started on the Windows build host (no JDK). */
public final class ReplicationApi {
  private ReplicationApi() {}

  public static String notice() {
    return "SYNTHETIC_CONNECT_NOT_A_SPARK_CLUSTER";
  }
}
