import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  stages: [
    { duration: "30s", target: 5 },
    { duration: "60s", target: 10 },
    { duration: "30s", target: 0 },
  ],
  thresholds: {
    http_req_failed: ["rate<0.01"],
    http_req_duration: ["p(95)<800"],
  },
};

const baseUrl = (__ENV.BASE_URL || "http://localhost:8000").replace(/\/$/, "");

export default function () {
  const health = http.get(`${baseUrl}/health/live/`);
  check(health, {
    "liveness returns 200": (response) => response.status === 200,
  });

  const jobs = http.get(`${baseUrl}/api/v1/careers/jobs/`);
  check(jobs, {
    "public jobs endpoint returns 200": (response) => response.status === 200,
  });

  sleep(1);
}
