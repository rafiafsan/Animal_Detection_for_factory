import socket
import psycopg2
from psycopg2 import sql

# Database configuration
DB_CONFIG = {
    "dbname": "cctv_ai",
    "user": "postgres",
    "password": "123456",
    "host": "172.17.4.199",
    "port": "5432",
}


def get_camera_conn():
    return psycopg2.connect(**DB_CONFIG)


def get_cameras_from_db():

    try:
        conn = get_camera_conn()
        print(
            f"Connected to database: {DB_CONFIG['dbname']} at {DB_CONFIG['host']}:{DB_CONFIG['port']}"
        )

        cursor = conn.cursor()

        query = "SELECT id, camera_name, rtsp FROM camera WHERE is_applicable_for_animal = true ORDER BY id ASC"
        cursor.execute(query)

        cameras = []
        for row in cursor.fetchall():
            cameras.append({"id": row[0], "camera_name": row[1], "rtsp": row[2]})

        cursor.close()
        conn.close()

        total_rows = len(cameras)
        print(f" Total cameras fetched: {total_rows} rows")
        print(f"Loaded {total_rows} cameras from database")
        return cameras

    except psycopg2.Error as e:
        print(f"Database error: {e}")
        return []
    except Exception as e:
        print(f"Error connecting to database: {e}")
        return []


def get_last_traverse_id():
    conn = None
    cur = None
    try:
        conn = get_camera_conn()
        cur = conn.cursor()
        cur.execute("SELECT last_traverse FROM category_wise_status WHERE category = 'animal detection'")
        row = cur.fetchone()
        if row and row[0] is not None:
            try:
                return int(row[0])
            except ValueError:
                return row[0]
        return None
    except Exception as e:
        print(f"Error getting last traverse ID: {e}")
        return None
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


def update_last_traverse_id(cam_id):
    conn = None
    cur = None
    try:
        conn = get_camera_conn()
        cur = conn.cursor()
        cur.execute("UPDATE category_wise_status SET last_traverse = %s WHERE category = 'animal detection'", (cam_id,))
        if cur.rowcount == 0:
            cur.execute("INSERT INTO category_wise_status (id, category, last_traverse) VALUES ((SELECT COALESCE(MAX(id), 0) + 1 FROM category_wise_status), 'animal detection', %s)", (cam_id,))
        conn.commit()
    except Exception as e:
        print(f"Error updating last traverse ID: {e}")
    finally:
        if cur:
            cur.close()
        if conn:
            conn.close()


def is_camera_online(url, timeout=1.0):
    try:
        host_port = url.split("@")[-1].split("/")[0]
        if ":" in host_port:
            host, port = host_port.split(":")
            port = int(port)
        else:
            host = host_port
            port = 554
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        s.connect((host, port))
        s.close()
        return True
    except:
        return False

if __name__ == "__main__":
    cameras = get_cameras_from_db()

    if not cameras:
        print("No camera found")
    else:
        print("Connection alright.")

    print("\nTesting last traverse ID functions:")
    last_id = get_last_traverse_id()
    print(f"Current last traverse ID in DB: {last_id}")