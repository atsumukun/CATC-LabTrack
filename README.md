# CATC LabTrack

LabTrack is CAT College’s shared laboratory equipment register. Students and instructors can look up an item, see which lab holds it, check how many units are available, and reserve what they need. Custodians use the same register to maintain inventory and track equipment from pickup to return.

The register serves Computer Engineering, Electrical Engineering, Computer Science, Engineering Technology, and Information Technology. Each equipment record has a unique asset code, a name, a lab location, a status, and counts for total and available units.

## Run the local demo

Use **JDK 25** and **Maven 3.6.3 or later**. From the project root, run the following commands. The first should report Java 25, and the second starts LabTrack.

```sh
mvn -v
mvn spring-boot:run
```

When the application starts, open the [local sign-in page](http://127.0.0.1:8080/login).

| Demo role | Username | Password |
|---|---|---|
| Student or instructor (USER) | `user` | `user-demo` |
| Custodian (ADMIN) | `admin` | `admin-demo` |

The demo starts with six equipment records. It stores data in memory, so restarting the application restores the sample inventory and clears reservations and edits.

## Try a reservation

1. Sign in as `user` and search for **Clamp Meter**. Check its lab location and available quantity.
2. Reserve one unit and open **My Reservations**. Find the reservation reference and planned return date, which is three days after the selected borrow date.
3. Sign out and sign in as `admin`. Use the reference to find the reservation and confirm pickup.
4. Record the return and check the inventory again. The returned unit is available for another reservation.

## Equipment API

The browser and API use the same inventory. Both demo roles can look up, create, and update equipment. Only custodians can delete equipment or change a reservation’s status.

| Action | Request | Successful response |
|---|---|---|
| List inventory | `GET /api/equipment` | `200 OK` with matching records |
| Search by lab location | `GET /api/equipment?location=Room%20301` | `200 OK` with records whose location contains “Room 301” |
| Look up one record | `GET /api/equipment/{id}` | `200 OK` with the equipment details |
| Add equipment | `POST /api/equipment` | `201 Created` with a generated ID |
| Update equipment | `PUT /api/equipment/{id}` | `200 OK` with the updated record |
| Delete equipment | `DELETE /api/equipment/{id}` | `204 No Content` |

In Postman, use **Basic Auth** with a demo account. Before creating, updating, or deleting a record, send `GET /api/csrf` with that account. Keep the session cookie and send the returned token under the header name supplied in the response.

Spring Security checks access before the controller validates the request. The equipment service checks that the asset code is unique, and the repository saves the record in H2 through Spring Data JPA. Updating a record with its own asset code succeeds. Reusing another record’s code returns `409 Conflict`. Invalid input returns `400 Bad Request`, and looking up an unknown ID returns `404 Not Found`.

## Development team

| Team member | Developer role | Main responsibilities |
|---|---|---|
| 1 | Team lead and integration developer | Coordinates the team’s work, prepares the demo inventory, and checks that a record created by one user can be retrieved by another. |
| 2 | Backend developer for inventory and reservations | Manages how equipment and reservations are stored. Enforces unique asset codes and keeps available quantities accurate when users reserve or return units. |
| 3 | REST API developer | Defines equipment and reservation requests and responses. Validates incoming data and returns clear errors for invalid input, missing records, and conflicts. |
| 4 | Security and admin dashboard developer | Manages sign-in, role permissions, and CSRF protection. Builds the custodian workflow for reviewing reservations, confirming pickups, and recording returns. |
| 5 | Student dashboard developer | Builds the screens students and instructors use to search by lab, check availability, reserve equipment, and view their reservation history. |

**AI-use note.** ChatGPT/Codex assisted with implementation, test preparation, and documentation.

