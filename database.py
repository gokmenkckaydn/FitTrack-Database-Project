import os

import bcrypt
import mysql.connector
from mysql.connector import Error


class Database:
    def __init__(self):
        self.host = os.environ.get("FITTRACK_DB_HOST", "localhost")
        self.user = os.environ.get("FITTRACK_DB_USER", "root")
        self.password = os.environ.get("FITTRACK_DB_PASSWORD", "")
        self.database = os.environ.get("FITTRACK_DB_NAME", "fitTrackDB")

    def connect(self):
        try:
            conn = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            if conn.is_connected():
                return conn
        except Error as error:
            print(f"Hata oluştu: {error}")
            return None

    def add_user(self, firstName, lastName, email, password, gender, age, height, weight):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor()
                sql = """
                    INSERT INTO Users(firstName, lastName, email, password, gender, age, height, weight)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """
                values = (firstName, lastName, email, password, gender, age, height, weight)
                cursor.execute(sql, values)
                conn.commit()
                return True
            except Error as error:
                print(f"Hata ile karşılaşıldı: {error}")
                return False
            finally:
                if conn.is_connected():
                    cursor.close()
                    conn.close()
        return False

    def check_user(self, email, password):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)
                sql = "SELECT userId, password FROM Users WHERE email=%s"
                cursor.execute(sql, (email,))
                user = cursor.fetchone()

                if user:
                    hashed_password = user["password"]

                    if bcrypt.checkpw(password.encode("utf-8"), hashed_password.encode("utf-8")):
                        return {
                            "success": True,
                            "message": "Giriş Başarılı",
                            "user_id": user["userId"]
                        }
                    else:
                        return {
                            "success": False,
                            "message": "Yanlış Şifre"
                        }
                else:
                    return {
                        "success": False,
                        "message": "Yanlış email"
                    }

            except Exception as e:
                print(f"Giriş kontrol hatası: {e}")
                return None
            finally:
                if conn.is_connected():
                    cursor.close()
                    conn.close()
        return None

    def check_mail(self, email):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor()
                sql = "SELECT * FROM Users WHERE email=%s"
                cursor.execute(sql, (email,))
                user = cursor.fetchone()

                if user:
                    return True
                return False

            except Exception as e:
                print(f"Mail kontrol hatası: {e}")
                return False
            finally:
                if conn.is_connected():
                    cursor.close()
                    conn.close()
        return False

    def get_all_foods(self):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)
                cursor.execute("SELECT * FROM Foods")
                return cursor.fetchall()
            except Exception as e:
                print(f"Besinleri çekme hatası: {e}")
                return []
            finally:
                if conn.is_connected():
                    cursor.close()
                    conn.close()
        return []

    def get_daily_logs(self, user_id, date_str):
        conn = self.connect()

        day_data = {
            "calories": 0,
            "protein": 0,
            "carbs": 0,
            "fat": 0,
            "meals": {
                "Kahvaltı": [],
                "Öğle Yemeği": [],
                "Akşam Yemeği": [],
                "Atıştırmalık": []
            }
        }

        if conn:
            try:
                cursor = conn.cursor(dictionary=True)

                query = """
                    SELECT 
                        d.logId,
                        d.mealType,
                        d.amount,
                        f.foodId,
                        f.foodName,
                        f.brand,
                        f.kcal,
                        f.protein,
                        f.carb,
                        f.fat,
                        f.unit
                    FROM DailyLogs d
                    JOIN Foods f ON d.foodId = f.foodId
                    WHERE d.userId = %s
                      AND DATE(d.loggedAt) = %s
                """

                cursor.execute(query, (user_id, date_str))
                rows = cursor.fetchall()

                for row in rows:
                    amount = float(row["amount"])

                    cals = float(row["kcal"]) * amount
                    prot = float(row["protein"]) * amount
                    carbs = float(row["carb"]) * amount
                    fat = float(row["fat"]) * amount

                    day_data["calories"] += cals
                    day_data["protein"] += prot
                    day_data["carbs"] += carbs
                    day_data["fat"] += fat

                    meal = row["mealType"]

                    if meal in day_data["meals"]:
                        display_amount = amount * 100

                        if display_amount.is_integer():
                            display_amount = int(display_amount)
                        else:
                            display_amount = round(display_amount, 1)

                        brand_text = f" • {row['brand']}" if row["brand"] else ""
                        unit_text = row["unit"] if row["unit"] else "g"

                        desc_text = f"{display_amount} {unit_text}{brand_text}"

                        day_data["meals"][meal].append({
                            "id": row["logId"],
                            "foodId": row["foodId"],
                            "amount": amount,
                            "name": row["foodName"],
                            "mealType": meal,
                            "data": {
                                "calories": round(cals),
                                "protein": round(prot, 1),
                                "carbs": round(carbs, 1),
                                "fat": round(fat, 1),
                                "desc": desc_text
                            }
                        })

            except Exception as e:
                print(f"Günlük log çekme hatası: {e}")
            finally:
                if conn.is_connected():
                    cursor.close()
                    conn.close()

        return day_data

    def add_daily_log(self, user_id, food_id, amount, meal_type, logged_at):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor()

                import datetime
                if isinstance(logged_at, datetime.datetime):
                    logged_at = logged_at.strftime("%Y-%m-%d %H:%M:%S")

                sql = """
                    INSERT INTO DailyLogs (userId, foodId, amount, mealType, loggedAt)
                    VALUES (%s, %s, %s, %s, %s)
                """

                cursor.execute(sql, (user_id, food_id, amount, meal_type, logged_at))
                conn.commit()

                print(">>> BAŞARILI: Veri SQL'e eklendi! <<<")
                return True

            except Error as error:
                print(f"\n!!! SQL HATASI PATLADI !!!\nSebep: {error}\n")
                return False
            finally:
                if conn.is_connected():
                    cursor.close()
                    conn.close()
        return False

    def update_daily_log(self, log_id, new_amount, new_meal_type):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor()

                cursor.execute(
                    """
                    UPDATE DailyLogs
                    SET amount = %s,
                        mealType = %s
                    WHERE logId = %s
                    """,
                    (new_amount, new_meal_type, log_id)
                )

                conn.commit()
                return True

            except Exception as e:
                print(f"Güncelleme hatası: {e}")
                return False
            finally:
                if conn.is_connected():
                    cursor.close()
                    conn.close()
        return False

    def update_daily_log_amount(self, log_id, new_amount):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor()

                cursor.execute(
                    "UPDATE DailyLogs SET amount = %s WHERE logId = %s",
                    (new_amount, log_id)
                )

                conn.commit()
                return True

            except Exception as e:
                print(f"Güncelleme hatası: {e}")
                return False
            finally:
                if conn.is_connected():
                    cursor.close()
                    conn.close()
        return False

    def delete_daily_log(self, log_id):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor()

                cursor.execute(
                    "DELETE FROM DailyLogs WHERE logId = %s",
                    (log_id,)
                )

                conn.commit()
                return True

            except Exception as e:
                print(f"Silme hatası: {e}")
                return False
            finally:
                if conn.is_connected():
                    cursor.close()
                    conn.close()
        return False

    def calculate_hybrid_tdee(self, user_id):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)

                cursor.execute(
                    """
                    SELECT 
                        u.gender,
                        u.age,
                        u.height,
                        b.weight,
                        b.bodyFat
                    FROM Users u
                    LEFT JOIN BodyStats b ON u.userId = b.userId
                    WHERE u.userId = %s
                    ORDER BY b.recordedAt DESC
                    LIMIT 1
                    """,
                    (user_id,)
                )

                data = cursor.fetchone()

                if not data:
                    return None

                weight = float(data["weight"])
                height = float(data["height"])
                age = int(data["age"])
                gender = data["gender"]
                body_fat = float(data["bodyFat"]) if data["bodyFat"] else 0

                if body_fat and body_fat > 0:
                    lean_body_mass = weight * (1 - (body_fat / 100))
                    bmr = 370 + (21.6 * lean_body_mass)
                    formula_used = "Katch-McArdle"
                else:
                    if gender == "Male":
                        bmr = (10 * weight) + (6.25 * height) - (5 * age) + 5
                    else:
                        bmr = (10 * weight) + (6.25 * height) - (5 * age) - 161

                    formula_used = "Mifflin-St Jeor"

                tdee = bmr * 1.55

                return {
                    "tdee": round(tdee),
                    "formula": formula_used
                }

            except Exception as e:
                print(f"TDEE hesaplanırken hata: {e}")
                return None
            finally:
                if conn.is_connected():
                    cursor.close()
                    conn.close()
        return None

    def get_user_details(self, user_id):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)

                cursor.execute(
                    """
                    SELECT 
                        u.gender,
                        u.age,
                        u.height,
                        u.weight,
                        b.neck,
                        b.waist,
                        b.hip,
                        b.bodyFat
                    FROM Users u
                    LEFT JOIN BodyStats b ON u.userId = b.userId
                    WHERE u.userId = %s
                    ORDER BY b.recordedAt DESC
                    LIMIT 1
                    """,
                    (user_id,)
                )

                return cursor.fetchone()

            except Exception as e:
                print(f"Kullanıcı detay çekme hatası: {e}")
                return None
            finally:
                if conn.is_connected():
                    cursor.close()
                    conn.close()
        return None

    def update_user_measurements(self, user_id, weight, height, neck, waist, hip, body_fat, tdee):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor()

                cursor.execute(
                    """
                    UPDATE Users
                    SET weight = %s,
                        height = %s
                    WHERE userId = %s
                    """,
                    (weight, height, user_id)
                )

                cursor.execute(
                    """
                    INSERT INTO BodyStats
                        (userId, weight, height, neck, waist, hip, bodyFat, tdee, recordedAt)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, NOW())
                    """,
                    (user_id, weight, height, neck, waist, hip, body_fat, tdee)
                )

                conn.commit()
                return True

            except Exception as e:
                print(f"Profil ölçüm güncelleme hatası: {e}")
                return False
            finally:
                if conn.is_connected():
                    cursor.close()
                    conn.close()
        return False

    def get_user_goal(self, user_id):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)

                cursor.execute(
                    """
                    SELECT
                        goalId,
                        targetWeight,
                        targetFat,
                        dailyDeficit,
                        deadline
                    FROM Goals
                    WHERE userId = %s
                    ORDER BY goalId DESC
                    LIMIT 1
                    """,
                    (user_id,)
                )

                return cursor.fetchone()

            except Exception as e:
                print(f"Hedef bilgisi çekme hatası: {e}")
                return None
            finally:
                if conn.is_connected():
                    cursor.close()
                    conn.close()
        return None

    def save_user_goal(self, user_id, target_weight, target_fat, daily_deficit, deadline):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)

                cursor.execute(
                    """
                    SELECT goalId
                    FROM Goals
                    WHERE userId = %s
                    ORDER BY goalId DESC
                    LIMIT 1
                    """,
                    (user_id,)
                )

                existing_goal = cursor.fetchone()

                if existing_goal:
                    cursor.execute(
                        """
                        UPDATE Goals
                        SET targetWeight = %s,
                            targetFat = %s,
                            dailyDeficit = %s,
                            deadline = %s
                        WHERE goalId = %s
                        """,
                        (
                            target_weight,
                            target_fat,
                            daily_deficit,
                            deadline,
                            existing_goal["goalId"]
                        )
                    )
                else:
                    cursor.execute(
                        """
                        INSERT INTO Goals 
                        (userId, targetWeight, targetFat, dailyDeficit, deadline)
                        VALUES (%s, %s, %s, %s, %s)
                        """,
                        (
                            user_id,
                            target_weight,
                            target_fat,
                            daily_deficit,
                            deadline
                        )
                    )

                conn.commit()
                return True

            except Exception as e:
                print(f"Hedef kaydetme hatası: {e}")
                return False
            finally:
                if conn.is_connected():
                    cursor.close()
                    conn.close()
        return False

    def get_deficit_variance_report(self, user_id):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)

                query = """
                    SELECT 
                        g.dailyDeficit AS Hedeflenen_Gunluk_Acik,
                        (MAX(b.bodyFat) - MIN(b.bodyFat)) AS Gerceklesen_Yag_Degisimi,
                        DATEDIFF(MAX(b.recordedAt), MIN(b.recordedAt)) AS Gecen_Gun_Sayisi
                    FROM Goals g
                    JOIN BodyStats b ON g.userId = b.userId
                    WHERE g.userId = %s
                    GROUP BY g.goalId
                    ORDER BY g.goalId DESC
                    LIMIT 1
                """

                cursor.execute(query, (user_id,))
                return cursor.fetchone()

            except Exception as e:
                print(f"Deficit raporu hatası: {e}")
                return None
            finally:
                if conn.is_connected():
                    cursor.close()
                    conn.close()
        return None

    def get_macro_percentage_report(self, user_id, start_date, end_date):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)

                query = """
                    SELECT 
                        SUM(f.protein * d.amount * 4) AS Toplam_Protein_Kcal,
                        SUM(f.carb * d.amount * 4) AS Toplam_Karb_Kcal,
                        SUM(f.fat * d.amount * 9) AS Toplam_Yag_Kcal,
                        (
                            SELECT tdee 
                            FROM BodyStats 
                            WHERE userId = %s 
                            ORDER BY recordedAt DESC 
                            LIMIT 1
                        ) AS Guncel_TDEE
                    FROM DailyLogs d
                    JOIN Foods f ON d.foodId = f.foodId
                    WHERE d.userId = %s
                      AND DATE(d.loggedAt) BETWEEN %s AND %s
                """

                cursor.execute(query, (user_id, user_id, start_date, end_date))
                return cursor.fetchone()

            except Exception as e:
                print(f"Makro yüzde raporu hatası: {e}")
                return None
            finally:
                if conn.is_connected():
                    cursor.close()
                    conn.close()
        return None

    def get_goal_projection_report(self, user_id):
        conn = self.connect()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)

                query = """
                    SELECT 
                        g.targetWeight,
                        g.targetFat,
                        b.weight AS Mevcut_Kilo,
                        b.bodyFat AS Mevcut_Yag,
                        (b.bodyFat - g.targetFat) AS Kapanmasi_Gereken_Fark,
                        g.deadline AS Hedef_Tarih,
                        DATEDIFF(g.deadline, CURRENT_DATE) AS Kalan_Gun_Sayisi
                    FROM Goals g
                    JOIN BodyStats b ON g.userId = b.userId
                    WHERE g.userId = %s
                    ORDER BY g.goalId DESC, b.recordedAt DESC
                    LIMIT 1
                """

                cursor.execute(query, (user_id,))
                return cursor.fetchone()

            except Exception as e:
                print(f"Hedef projeksiyon raporu hatası: {e}")
                return None
            finally:
                if conn.is_connected():
                    cursor.close()
                    conn.close()
        return None