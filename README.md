# CATC LabTrack

LabTrack is CAT College’s shared laboratory equipment register. Students can look up an item, see which lab holds it, check how many units are available, and reserve what they need. Custodians use the same register to maintain inventory and track equipment from pickup to return.

The register serves Computer Engineering, Electrical Engineering, Electronics Engineering, Computer Science, Engineering Technology, and Information Technology. Each equipment record has a unique asset code, a name, a lab location, a status, and counts for total and available units.

## Run the local demo

Use **JDK 25** and **Maven 3.6.3 or later**. From the project root, run the following commands. The first should report Java 25, and the second starts LabTrack.

```sh
mvn -v
mvn spring-boot:run
```

When the application starts, open the [local sign-in page](http://127.0.0.1:8080/login).

| Demo role | Username | Password |
|---|---|---|
| Student (USER) | `user` | `user-demo` |
| Custodian (ADMIN) | `admin` | `admin-demo` |

The demo starts with six equipment records. It stores data in memory, so restarting the application restores the sample inventory and clears reservations and edits.

## Try a reservation

Each student can have **three items total** across pending reservations and borrowed equipment. Two meters and one clamp use all three places. A return or cancellation frees the corresponding places.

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

| Member | Developer role | What they build and demonstrate |
|---|---|---|
| 1 | Team leader, database and backend developer | Maintains the project setup and integration, designs the database, and implements inventory queries, asset-code constraints, and borrowing rules. Shows that an item can keep its own asset code on update and that assigning another item's code is rejected. |
| 2 | Project designer and frontend developer | Designs the screens and builds the inventory list, search, equipment form, and reservation workflow. Demonstrates how a student finds an item and sees their remaining borrowing allowance. |
| 3 | REST API developer | Builds the create, list, view, update, and delete endpoints. Validates incoming JSON and handles invalid input, missing records, and duplicate codes. Demonstrates a successful create and a rejected invalid request. |
| 4 | Security developer | Sets up database-backed USER and ADMIN accounts, BCrypt password hashing, HTTP Basic authentication, and CSRF protection. Shows that a USER with a valid token gets `403 Forbidden` on deletion and that an ADMIN can delete the same item. |
| 5 | Testing and demo developer | Maintains the shared HTTP requests, runs the ten equipment checks, and records expected and actual results. Verifies the browser workflows and demonstrates the borrowing limit. |

**AI-use note.** ChatGPT/Codex and Claude assisted with implementation, test preparation, and documentation.

**The Team's Note:** The final write-up (editable and pdf files) and presentation tool is attached in **docs** folder with subfolder named **week 3**.
