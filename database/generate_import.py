#!/usr/bin/env python3
"""
Bookstore Import Data Generator
Generates CSV files for importing 1000+ books with EN/SI translations into the bookstore database.
"""

import csv
import random
import uuid
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict, Optional
import json
import os

# Helper function for SQL escaping
def sql_escape(s: str) -> str:
    """Escape single quotes for SQL."""
    return s.replace("'", "''")

# Repository directory (directory where this script lives)
SCRIPT_DIR = Path(__file__).parent.absolute()

# ============================================================================
# CONFIGURATION
# ============================================================================
TARGET_BOOK_COUNT = 1000
OUTPUT_DIR = SCRIPT_DIR / "import_data"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================================
# MASTER BOOK DATA - Provided list + Popular series
# ============================================================================

# Base books from user's list (title, author)
USER_BOOKS = [
    ("The Psychology of Money", "Morgan Housel"),
    ("The Most Important Thing: Uncommon Sense for the Thoughtful Investor", "Howard Marks"),
    ("Thinking in Bets: Making Smarter Decisions When You Don't Have All the Facts", "Annie Duke"),
    ("The Intelligent Investor", "Benjamin Graham"),
    ("The Little Book of Common Sense Investing", "John C. Bogle"),
    ("A Random Walk Down Wall Street", "Burton G. Malkiel"),
    ("Reminiscences of a Stock Operator", "Edwin Lefèvre"),
    ("How to Trade in Stocks", "Jesse Livermore"),
    ("The Seven Principles for Making Marriage Work", "John M. Gottman & Nan Silver"),
    ("Nonviolent Communication: A Language of Life", "Marshall B. Rosenberg"),
    ("Eight Dates: Essential Conversations for a Lifetime of Love", "John Gottman, Julie Schwartz Gottman, Doug Abrams & Rachel Carlton Abrams"),
    ("Hold Me Tight: Seven Conversations for a Lifetime of Love", "Sue Johnson"),
    ("Fair Play: A Game-Changing Solution for When You Have Too Much to Do", "Eve Rodsky"),
    ("Boundaries", "Henry Cloud & John Townsend"),
    ("The Book You Wish Your Parents Had Read", "Philippa Perry"),
    ("How to Talk So Kids Will Listen & Listen So Kids Will Talk", "Adele Faber & Elaine Mazlish"),
    ("The Whole-Brain Child", "Daniel J. Siegel & Tina Payne Bryson"),
    ("No-Drama Discipline", "Daniel J. Siegel & Tina Payne Bryson"),
    ("The 5 Love Languages", "Gary Chapman"),
    ("Feel Alive with Love: Have a Heart Talk", "Cliff Durfee"),
    ("Getting the Love You Want", "Harville Hendrix"),
    ("Keeping the Love You Find", "Harville Hendrix"),
    ("Lasting Love", "Gay Hendricks & Kathlyn Hendricks"),
    ("Make Your Kid a Money Genius", "Beth Kobliner"),
    ("Men Are from Mars, Women Are from Venus", "John Gray"),
    ("Practicing Radical Honesty", "Brad Blanton"),
    ("Radical Honesty", "Brad Blanton"),
    ("The Soulmate Secret", "Arielle Ford"),
    ("The Truth Option", "Will Schutz"),
    ("One Up on Wall Street", "Peter Lynch"),
    ("Common Stocks and Uncommon Profits", "Philip A. Fisher"),
    ("The Five Rules for Successful Stock Investing", "Pat Dorsey"),
    ("Financial Statements", "Thomas R. Ittelson"),
    ("Financial Shenanigans", "Howard M. Schilit, Jeremy Perler & Yoni Engelhart"),
    ("The Outsiders: Eight Unconventional CEOs", "William N. Thorndike"),
    ("Financial Statement Analysis and Security Valuation", "Stephen H. Penman"),
    ("Trade Like an O'Neil Disciple", "Gil Morales & Chris Kacher"),
    ("Trade Like a Stock Market Wizard", "Mark Minervini"),
    ("How I Made Two Million Dollars in the Stock Market", "Nicolas Darvas"),
    ("Super Performance Stocks", "Richard Love"),
    ("Poor Charlie's Almanack", "Charlie Munger"),
    ("How to Buy Stocks", "Louis Engel"),
    ("How I Helped More Than 10,000 Investors to Profit in Stocks", "E. George Schaefer"),
    ("My Own Story", "Bernard M. Baruch"),
    ("Profile of a Growth Stock", "Kermit Zieg & Susannah H. Zieg"),
    ("The Sophisticated Investor", "Burton Crane"),
    ("Evidence-Based Technical Analysis", "David R. Aronson"),
    ("Machine Learning for Asset Managers", "Marcos M. López de Prado"),
    ("Designing Machine Learning Systems", "Chip Huyen"),
    ("Advances in Financial Machine Learning", "Marcos López de Prado"),
    ("Systematic Trading", "Robert Carver"),
    ("Quantitative Trading", "Ernest P. Chan"),
    ("Trading Systems and Methods", "Perry J. Kaufman"),
    ("Trading in the Zone", "Mark Douglas"),
    ("The Daily Trading Coach", "Brett N. Steenbarger"),
    ("The Playbook", "Mike Bellafiore"),
    ("The New Trading for a Living", "Alexander Elder"),
    ("Secrets for Profiting in Bull and Bear Markets", "Stan Weinstein"),
    ("Technical Analysis of Stock Trends", "Robert D. Edwards & John Magee"),
    ("Technical Analysis of the Financial Markets", "John J. Murphy"),
    ("Technical Analysis Explained", "Martin J. Pring"),
    ("Getting Started in Technical Analysis", "Jack D. Schwager"),
    ("Encyclopedia of Chart Patterns", "Thomas N. Bulkowski"),
    ("Japanese Candlestick Charting Techniques", "Steve Nison"),
    ("Mastering the Trade", "John F. Carter"),
    ("Technical Analysis from A to Z", "Steven B. Achelis"),
    ("The Candlestick Course", "Steve Nison"),
    ("Trading for a Living", "Alexander Elder"),
    ("The Dow Theory", "Robert Rhea"),
    ("The Dow Theory Today", "Richard Russell"),
    ("The Stock Market Barometer", "William P. Hamilton"),
    ("Winning on Wall Street", "Marty Zweig"),
    ("Elliott Wave Principle", "A. J. Frost & Robert R. Prechter Jr."),
    ("In-Depth Guide to Price Action Trading", "Laurentiu Damir"),
    ("Supertiming", "Robert C. Beckman"),
    ("Swing Trading with Options", "Ivanhoff"),
    ("Tape Reading and Market Tactics", "Humphrey B. Neill"),
    ("The Definitive Guide to Point and Figure", "Jeremy du Plessis"),
    ("The Logical Trader", "Mark Fisher"),
    ("Traders of the New Era", "Fernando Oliveira"),
    ("Economics in One Lesson", "Henry Hazlitt"),
    ("The Millionaire Next Door", "Thomas J. Stanley & William D. Danko"),
    ("The Housing Boom and Bust", "Thomas Sowell"),
    ("The Millionaire in You", "Michael LeBoeuf"),
    ("The Millionaire Mind", "Thomas J. Stanley"),
    ("The Wealthy Barber", "David Chilton"),
    ("The Changing World Order", "Ray Dalio"),
    ("The Automatic Millionaire", "David Bach"),
    ("The Richest Man in Babylon", "George S. Clason"),
    ("Acres of Diamonds", "Russell H. Conwell"),
    ("Cashflow Quadrant", "Robert T. Kiyosaki"),
    ("Conversations with Millionaires", "Mike Litman, Jason Oman et al."),
    ("Financial Freedom Explained", "Kizzi Nkwocha"),
    ("It's Not About the Money", "Bob Proctor"),
    ("Money Master the Game", "Tony Robbins"),
    ("Money, and the Law of Attraction", "Esther & Jerry Hicks"),
    ("Multiple Streams of Income", "Robert G. Allen"),
    ("Multiple Streams of Internet Income", "Robert G. Allen"),
    ("Rich Dad Poor Dad", "Robert T. Kiyosaki"),
    ("Secrets of the Millionaire Mind", "T. Harv Eker"),
    ("Start Over, Finish Rich", "David Bach"),
    ("The Armchair Millionaire", "Lewis Schiff & Douglas Gerlach"),
    ("The Courage to Be Rich", "Suze Orman"),
    ("The Millionaire Course", "Mark Allen"),
    ("The Millionaire Mindset", "Gerry Robert"),
    ("The Miracle of Tithing", "Mark Victor Hansen"),
    ("The One Minute Millionaire", "Mark Victor Hansen & Robert G. Allen"),
    ("The Soul of Money", "Lynne Twist"),
    ("Think and Grow Rich: A Black Choice", "Dennis P. Kimbro"),
    ("Designing Data-Intensive Applications", "Martin Kleppmann"),
    ("The Pragmatic Programmer", "David Thomas & Andrew Hunt"),
    ("Code Complete", "Steve McConnell"),
    ("Refactoring: Improving the Design of Existing Code", "Martin Fowler"),
    ("Clean Code", "Robert C. Martin"),
    ("Domain-Driven Design", "Eric Evans"),
    ("Design Patterns", "Erich Gamma, Richard Helm, Ralph Johnson & John Vlissides"),
    ("System Design Interview", "Alex Xu"),
    ("Cracking the Coding Interview", "Gayle Laakmann McDowell"),
    ("Good to Great", "Jim Collins"),
    ("The E-Myth Revisited", "Michael E. Gerber"),
    ("The Goal", "Eliyahu M. Goldratt"),
    ("Blue Ocean Strategy", "W. Chan Kim & Renée Mauborgne"),
    ("Built to Last", "Jim Collins & Jerry I. Porras"),
    ("Buy Back Your Time", "Dan Martell"),
    ("DotCom Secrets", "Russell Brunson"),
    ("E-Myth Mastery", "Michael E. Gerber"),
    ("Execution", "Larry Bossidy & Ram Charan"),
    ("Expert Secrets", "Russell Brunson"),
    ("Getting Things Done: The ABCs of Time Management", "Edwin C. Bliss"),
    ("Key Person of Influence", "Daniel Priestley"),
    ("Mastering the Rockefeller Habits", "Verne Harnish"),
    ("Oversubscribed", "Daniel Priestley"),
    ("Principles", "Ray Dalio"),
    ("Start Small, Finish Big", "Fred DeLuca with John B. Hayes"),
    ("The Entrepreneurial Imperative", "Carl J. Schramm"),
    ("The Five Temptations of a CEO", "Patrick M. Lencioni"),
    ("The New One Minute Manager", "Kenneth Blanchard & Spencer Johnson"),
    ("Who Says Elephants Can't Dance?", "Louis V. Gerstner Jr."),
    ("Zero to One", "Peter Thiel with Blake Masters"),
    ("1501 Ways to Reward Employees", "Bob Nelson"),
    ("Chicken Soup for the Entrepreneur's Soul", "Jack Canfield, Mark Victor Hansen et al."),
    ("Chicken Soup for the Soul at Work", "Jack Canfield, Mark Victor Hansen et al."),
    ("Delivering Happiness", "Tony Hsieh"),
    ("Do What You Love, The Money Will Follow", "Marsha Sinetar"),
    ("Go-Givers Sell More", "Bob Burg & John David Mann"),
    ("It's Not About You", "Bob Burg & John David Mann"),
    ("Jack: Straight from the Gut", "Jack Welch"),
    ("Managing the Obvious", "Charles A. Coonradt, Jack M. Lyons & Richard Williams"),
    ("Networking Is a Contact Sport", "Joe Sweeney"),
    ("Obvious Adams", "Robert R. Updegraff"),
    ("Swim with the Sharks without Being Eaten Alive", "Harvey Mackay"),
    ("Ten Natural Laws of Successful Time and Life Management", "Hyrum W. Smith"),
    ("The 100 Absolutely Unbreakable Laws of Business Success", "Brian Tracy"),
    ("The 38 Letters from J. D. Rockefeller to His Son", "John D. Rockefeller"),
    ("The Answer", "John Assaraf & Murray Smith"),
    ("The Game of Work", "Charles A. Coonradt"),
    ("The Go-Giver", "Bob Burg & John David Mann"),
    ("The Spirit to Serve: Marriott's Way", "J. W. Marriott Jr."),
    ("The Thank You Economy", "Gary Vaynerchuk"),
    ("What Color Is Your Parachute?", "Richard N. Bolles"),
    ("Work Less, Make More", "Jennifer White"),
    ("Deep Work", "Cal Newport"),
    ("First Things First", "Stephen R. Covey, A. Roger Merrill & Rebecca R. Merrill"),
    ("Getting Things Done: The Art of Stress-Free Productivity", "David Allen"),
    ("Influence: The Psychology of Persuasion", "Robert B. Cialdini"),
    ("Never Split the Difference", "Chris Voss & Tahl Raz"),
    ("How to Win Friends and Influence People", "Dale Carnegie"),
    ("Feel the Fear and Do It Anyway", "Susan Jeffers"),
    ("The Power of Habit", "Charles Duhigg"),
    ("Are You Ready to Succeed?", "Srikumar S. Rao"),
    ("Authentic Happiness", "Martin E. P. Seligman"),
    ("Communicate with Confidence", "Dianna Booher"),
    ("Doing It Now", "Edwin C. Bliss"),
    ("Drive: The Surprising Truth About What Motivates Us", "Daniel H. Pink"),
    ("Failing Forward", "John C. Maxwell"),
    ("Flourish", "Martin E. P. Seligman"),
    ("Getting to Yes", "Roger Fisher & William Ury"),
    ("How to Say It at Work", "Jack Griffin"),
    ("No Excuses!", "Brian Tracy"),
    ("Talent Is Overrated", "Geoff Colvin"),
    ("The 21 Success Secrets of Self-Made Millionaires", "Brian Tracy"),
    ("The 5 Second Rule", "Mel Robbins"),
    ("The Art of Possibility", "Rosamund Stone Zander & Benjamin Zander"),
    ("The Dip", "Seth Godin"),
    ("The Greatest Salesman in the World", "Og Mandino"),
    ("The How of Happiness", "Sonja Lyubomirsky"),
    ("The Magic of Thinking Big", "David J. Schwartz"),
    ("The Power of Focus", "Jack Canfield, Mark Victor Hansen & Les Hewitt"),
    ("The Power of Full Engagement", "Jim Loehr & Tony Schwartz"),
    ("The Procrastinator's Handbook", "Rita Emmett"),
    ("The Six Pillars of Self-Esteem", "Nathaniel Branden"),
    ("The Slight Edge: SUCCESS for Teens", "The Success Foundation"),
    ("The Talent Code", "Daniel Coyle"),
    ("Chicken Soup for the Soul (20th Anniversary Edition)", "Jack Canfield, Mark Victor Hansen & Amy Newmark"),
    ("Chicken Soup for the Soul: Unlocking the Secrets to Living Your Dreams", "Jack Canfield & Mark Victor Hansen"),
    ("Networking Like a Pro", "Ivan Misner"),
    ("The Aladdin Factor", "Jack Canfield & Mark Victor Hansen"),
    ("The Hebrew Bible: A Translation with Commentary", "Robert Alter"),
    ("Brave New World", "Aldous Huxley"),
    ("Fahrenheit 451", "Ray Bradbury"),
    ("Nineteen Eighty-Four (1984)", "George Orwell"),
    ("The Sovereign Individual", "James Dale Davidson & Lord William Rees-Mogg"),
    ("The Structure of Scientific Revolutions", "Thomas S. Kuhn"),
    ("The Creature from Jekyll Island", "G. Edward Griffin"),
    ("Intellectuals and Society", "Thomas Sowell"),
    ("Mastery", "Robert Greene"),
    ("Psycho-Cybernetics", "Maxwell Maltz"),
    ("The 48 Laws of Power", "Robert Greene"),
    ("The Ghost in the Machine", "Arthur Koestler"),
    ("The Grand Failure", "Zbigniew K. Brzezinski"),
    ("The Gulag Archipelago", "Aleksandr Solzhenitsyn"),
    ("50 Prosperity Classics", "Tom Butler-Bowdon"),
    ("50 Success Classics", "Tom Butler-Bowdon"),
    ("A Complaint-Free World", "Will Bowen"),
    ("A Course in Miracles", "Helen Schucman"),
    ("A Guide to Confident Living", "Norman Vincent Peale"),
    ("All You Can Do Is All You Can Do", "A. L. Williams"),
    ("As a Man Thinketh", "James Allen"),
    ("Ask and It Is Given", "Esther & Jerry Hicks"),
    ("Awaken the Giant Within", "Anthony Robbins"),
    ("Before Happiness", "Shawn Achor"),
    ("Choose Them Wisely: Thoughts Become Things!", "Mike Dooley"),
    ("Create Your Own Future", "Brian Tracy"),
    ("Creating Affluence", "Deepak Chopra"),
    ("Cultivating an Unshakable Character", "Jim Rohn"),
    ("Dare to Win", "Jack Canfield & Mark Victor Hansen"),
    ("Divine Intuition", "Lynn A. Robinson"),
    ("Don't Sweat the Small Stuff... and It's All Small Stuff", "Richard Carlson"),
    ("Everything You Need to Know to Feel Go(o)d", "Candace B. Pert"),
    ("Excuse Me, Your Life Is Waiting", "Lynn Grabhorn"),
    ("Expect Miracles", "Joe Vitale"),
    ("Extreme Success", "Richard Fettke"),
    ("Frequency: The Power of Personal Vibration", "Penney Peirce"),
    ("Genius: The Modern View", "David Brooks"),
    ("How to Use What You've Got to Get What You Want", "Marilyn Tam"),
    ("Inspiration: Your Ultimate Calling", "Wayne W. Dyer"),
    ("It's Not Over Until You Win", "Les Brown"),
    ("Jack Canfield's Key to Living the Law of Attraction", "Jack Canfield"),
    ("Life Lessons for Mastering the Law of Attraction", "Jack Canfield, Jeanna Gabellini & Eva Gregory"),
    ("Life Strategies: Doing What Works, Doing What Matters", "Phillip C. McGraw"),
    ("Little Things Matter", "Todd Smith"),
    ("Loving What Is", "Byron Katie"),
    ("Magnetizing Your Heart's Desire", "Sharon A. Warren"),
    ("Master Success", "Bill Fitzpatrick"),
    ("More Notes from the Universe", "Mike Dooley"),
    ("Napoleon Hill's Keys to Success", "Matthew Sartwell (ed.)"),
    ("Notes from the Universe", "Mike Dooley"),
    ("Outliers", "Malcolm Gladwell"),
    ("Peak Performance: Mental Training Techniques", "Charles A. Garfield & Hal Z. Bennett"),
    ("Peak Performers: The New Heroes of American Business", "Charles Garfield"),
    ("Play to Win: Choosing Growth Over Fear in Work and Life", "Larry Wilson & Hersch Wilson"),
    ("Positivity", "Barbara Fredrickson"),
    ("Power vs. Force", "David R. Hawkins"),
    ("Powerhunch: Living an Intuitive Life", "Marcia Emery"),
    ("Practical Intuition", "Laura Day"),
    ("Practical Intuition for Success", "Laura Day"),
    ("Quantum Power of Thought", "Grant Trevithick"),
    ("Real Moments", "Barbara DeAngelis"),
    ("Rudy's Rules for Success", "Rudy Ruettiger & Mike Celizic"),
    ("Scorekeeping for Success", "Charles A. Coonradt"),
    ("See You at the Top", "Zig Ziglar"),
    ("Seven Strategies for Wealth and Happiness", "Jim Rohn"),
    ("Success Through a Positive Mental Attitude", "Napoleon Hill & W. Clement Stone"),
    ("Teaching the Attraction Principle to Children", "Chick Moorman & Thomas Haller"),
    ("Thanks!: How the New Science of Gratitude Can Make You Happier", "Robert A. Emmons"),
    ("The Alchemist", "Paulo Coelho"),
    ("The Amazing Power of Deliberate Intent", "Esther & Jerry Hicks"),
    ("The Art of Exceptional Living", "Jim Rohn"),
    ("The Astonishing Power of Emotions", "Esther & Jerry Hicks"),
    ("The Attractor Factor", "Joe Vitale"),
    ("The Autobiography of a Yogi", "Paramahansa Yogananda"),
    ("The Biology of Belief", "Bruce H. Lipton"),
    ("The Challenge to Succeed", "Jim Rohn"),
    ("The Corporate Mystic 2.0", "Gay Hendricks & Kate Ludeman"),
    ("The DNA of Success", "Jack M. Zufelt"),
    ("The Dynamic Laws of Prosperity", "Catherine Ponder"),
    ("The Executive Mystic", "Barrie Dolnick"),
    ("The Field", "Lynne McTaggart"),
    ("The Five Major Pieces to the Life Puzzle", "Jim Rohn"),
    ("The Four Agreements", "Don Miguel Ruiz"),
    ("The Great Crossover", "Dan Sullivan, Babs Smith & Michel Néray"),
    ("The Happiness Advantage", "Shawn Achor"),
    ("The Happiness Project", "Gretchen Rubin"),
    ("The Key", "Joe Vitale"),
    ("The Law of Attraction", "Esther & Jerry Hicks"),
    ("The Law of Success", "Napoleon Hill"),
    ("The Magic of Believing", "Claude M. Bristol"),
    ("The Myths of Happiness", "Sonja Lyubomirsky"),
    ("The Official Guide to Success", "Tom Hopkins"),
    ("The Power of Positive Habits", "Dan Robey"),
    ("The Science of Getting Rich", "Wallace D. Wattles"),
    ("The Science of Success", "James A. Ray"),
    ("The Seasons of Life", "Jim Rohn"),
    ("The Secret", "Rhonda Byrne"),
    ("The Secret Code of Success", "Noah St. John"),
    ("The Sedona Method", "Hale Dwoskin"),
    ("The Seven Spiritual Laws of Success", "Deepak Chopra"),
    ("The Spirituality of Success", "Vincent M. Roazzi"),
    ("The Street Kid's Guide to Having It All", "John Assaraf"),
    ("The Success Principles for Teens", "Jack Canfield & Kent Healy"),
    ("The Success System That Never Fails", "W. Clement Stone"),
    ("The Traits of Champions", "Andrew Wood & Brian Tracy"),
    ("The Vortex", "Esther & Jerry Hicks"),
    ("Unlimited Power", "Anthony Robbins"),
    ("What Makes the Great Great", "Dennis P. Kimbro"),
    ("You Can Have It All", "Arnold M. Patent"),
    ("You Were Born Rich", "Bob Proctor"),
    ("Zero Limits", "Joe Vitale & Mark J. Ryan"),
    ("Thought Conditioners", "Norman Vincent Peale"),
    ("8 Minutes in the Morning", "Jorge Cruise"),
    ("Body for Life", "Bill Phillips"),
    ("Eliminating Stress, Finding Inner Peace", "Brian Weiss"),
    ("Life After Life", "Raymond A. Moody Jr."),
    ("The 24-Hour Turnaround", "Jay Williams"),
    ("The Blood Sugar Solution", "Mark Hyman"),
    ("The Mars and Venus Diet and Exercise Solution", "John Gray"),
    ("The Ultimate Fit or Fat", "Covert Bailey"),
    ("The Virgin Diet", "JJ Virgin"),
    ("1001 Ways to Market Your Books", "John Kremer"),
    ("Is There a Book Inside You?", "Dan Poynter & Mindy Bingham"),
    ("Marketing Your Books", "Marilyn Ross & Tom Ross"),
    ("Putting Your Passion Into Print", "Arielle Eckstut & David Sterry"),
    ("The Awful Truth About Publishing", "John Boswell"),
    ("The Children's Picture Book: How to Write It, How to Sell It", "Ellen Roberts"),
    ("The Complete Guide to Self-Publishing", "Marilyn Ross & Sue Collier"),
    ("Write the Perfect Book Proposal", "Jeff Herman & Deborah M. Adams"),
    ("Writing Down the Bones", "Natalie Goldberg"),
    ("Introduction to Algorithms", "Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest & Clifford Stein"),
    ("The Investment Company Fact Book", "Investment Company Institute"),
    ("How to Make Money in Stocks: Desk Diary 2005", "William J. O'Neil"),
    ("Investor's Business Daily Guide to the Markets", "Investor's Business Daily"),
    ("Einstein — unidentified book/reference", "Unknown"),
    ("The Law", "Frédéric Bastiat"),
    ("The 4-Hour Workweek", "Timothy Ferriss"),
    ("Unscripted: Life, Liberty, and the Pursuit of Entrepreneurship", "M. J. DeMarco"),
    ("The 7 Habits of Highly Effective People", "Stephen R. Covey"),
    ("The Slight Edge", "Jeff Olson"),
    ("24 Essential Lessons for Investment Success", "William J. O'Neil"),
    ("How to Make Money in Stocks", "William J. O'Neil"),
    ("How to Make Money in Stocks: Getting Started", "Matthew Galgani"),
    ("How to Make Money in Stocks: Success Stories", "Amy Smith"),
    ("How to Make Money Selling Stocks Short", "William J. O'Neil"),
    ("The How to Make Money in Stocks Complete Investing System", "William J. O'Neil"),
    ("The Successful Investor", "William J. O'Neil"),
    ("Market Wizards: Interviews with Top Traders", "Jack D. Schwager"),
    ("The Battle for Investment Survival", "G. M. Loeb"),
    ("Mindset: The New Psychology of Success", "Carol S. Dweck"),
    ("The Success Principles", "Jack Canfield & Janet Switzer"),
    ("Think and Grow Rich", "Napoleon Hill"),
    ("Machine Learning for Algorithmic Trading (2nd Edition)", "Stefan Jansen"),
    ("Maximum Trading Gains with Anchored VWAP", "Brian Shannon"),
    ("Technical Analysis Using Multiple Timeframes", "Brian Shannon"),
    ("One Good Trade", "Mike Bellafiore"),
    ("The Disciplined Trader", "Mark Douglas"),
    ("The Kybalion", "Three Initiates"),
    ("The Power of Intention", "Wayne W. Dyer"),
    ("The Power of Now", "Eckhart Tolle"),
    ("The Power of Positive Thinking", "Norman Vincent Peale"),
]

# ============================================================================
# POPULAR SERIES TO ADD
# ============================================================================

WITCHER_BOOKS = [
    ("The Last Wish", "Andrzej Sapkowski"),
    ("Sword of Destiny", "Andrzej Sapkowski"),
    ("Blood of Elves", "Andrzej Sapkowski"),
    ("Time of Contempt", "Andrzej Sapkowski"),
    ("Baptism of Fire", "Andrzej Sapkowski"),
    ("The Tower of the Swallow", "Andrzej Sapkowski"),
    ("The Lady of the Lake", "Andrzej Sapkowski"),
    ("Season of Storms", "Andrzej Sapkowski"),
]

DUNE_BOOKS = [
    ("Dune", "Frank Herbert"),
    ("Dune Messiah", "Frank Herbert"),
    ("Children of Dune", "Frank Herbert"),
    ("God Emperor of Dune", "Frank Herbert"),
    ("Heretics of Dune", "Frank Herbert"),
    ("Chapterhouse: Dune", "Frank Herbert"),
    ("Hunters of Dune", "Brian Herbert & Kevin J. Anderson"),
    ("Sandworms of Dune", "Brian Herbert & Kevin J. Anderson"),
]

HUNGER_GAMES_BOOKS = [
    ("The Hunger Games", "Suzanne Collins"),
    ("Catching Fire", "Suzanne Collins"),
    ("Mockingjay", "Suzanne Collins"),
    ("The Ballad of Songbirds and Snakes", "Suzanne Collins"),
    ("Sunrise on the Reaping", "Suzanne Collins"),
]

GOT_BOOKS = [
    ("A Game of Thrones", "George R. R. Martin"),
    ("A Clash of Kings", "George R. R. Martin"),
    ("A Storm of Swords", "George R. R. Martin"),
    ("A Feast for Crows", "George R. R. Martin"),
    ("A Dance with Dragons", "George R. R. Martin"),
    ("The Winds of Winter", "George R. R. Martin"),
    ("A Dream of Spring", "George R. R. Martin"),
]

LOTR_BOOKS = [
    ("The Hobbit", "J.R.R. Tolkien"),
    ("The Fellowship of the Ring", "J.R.R. Tolkien"),
    ("The Two Towers", "J.R.R. Tolkien"),
    ("The Return of the King", "J.R.R. Tolkien"),
    ("The Silmarillion", "J.R.R. Tolkien"),
    ("Unfinished Tales", "J.R.R. Tolkien"),
]

BEAST_QUEST_BOOKS = [
    ("Beast Quest: Ferno the Fire Dragon", "Adam Blade"),
    ("Beast Quest: Sepron the Sea Serpent", "Adam Blade"),
    ("Beast Quest: Arcta the Mountain Giant", "Adam Blade"),
    ("Beast Quest: Tagus the Horse-Man", "Adam Blade"),
    ("Beast Quest: Nanook the Snow Monster", "Adam Blade"),
    ("Beast Quest: Epos the Flame Bird", "Adam Blade"),
    ("Beast Quest: Zepha the Monster Squid", "Adam Blade"),
    ("Beast Quest: Claw the Giant Monkey", "Adam Blade"),
    ("Beast Quest: Soltra the Stone Charmer", "Adam Blade"),
    ("Beast Quest: Vipero the Snake Man", "Adam Blade"),
]

FIFTY_SHADES_BOOKS = [
    ("Fifty Shades of Grey", "E.L. James"),
    ("Fifty Shades Darker", "E.L. James"),
    ("Fifty Shades Freed", "E.L. James"),
    ("Grey: Fifty Shades of Grey as Told by Christian", "E.L. James"),
    ("Darker: Fifty Shades Darker as Told by Christian", "E.L. James"),
    ("Freed: Fifty Shades Freed as Told by Christian", "E.L. James"),
]

ALEX_RIDER_BOOKS = [
    ("Stormbreaker", "Anthony Horowitz"),
    ("Point Blanc", "Anthony Horowitz"),
    ("Skeleton Key", "Anthony Horowitz"),
    ("Eagle Strike", "Anthony Horowitz"),
    ("Scorpia", "Anthony Horowitz"),
    ("Ark Angel", "Anthony Horowitz"),
    ("Snakehead", "Anthony Horowitz"),
    ("Crocodile Tears", "Anthony Horowitz"),
    ("Scorpia Rising", "Anthony Horowitz"),
    ("Nightshade", "Anthony Horowitz"),
    ("Nightshade Revenge", "Anthony Horowitz"),
]

FAMOUS_FIVE_BOOKS = [
    ("Five on a Treasure Island", "Enid Blyton"),
    ("Five Go Adventuring Again", "Enid Blyton"),
    ("Five Run Away Together", "Enid Blyton"),
    ("Five Go to Smuggler's Top", "Enid Blyton"),
    ("Five Go Off in a Caravan", "Enid Blyton"),
    ("Five on Kirrin Island Again", "Enid Blyton"),
    ("Five Go Off to Camp", "Enid Blyton"),
    ("Five Get into Trouble", "Enid Blyton"),
    ("Five Fall into Adventure", "Enid Blyton"),
    ("Five on a Hike Together", "Enid Blyton"),
]

# Additional classic/popular books
ADDITIONAL_BOOKS = [
    ("1984", "George Orwell"),
    ("Animal Farm", "George Orwell"),
    ("To Kill a Mockingbird", "Harper Lee"),
    ("Pride and Prejudice", "Jane Austen"),
    ("The Great Gatsby", "F. Scott Fitzgerald"),
    ("One Hundred Years of Solitude", "Gabriel García Márquez"),
    ("The Catcher in the Rye", "J.D. Salinger"),
    ("The Lord of the Flies", "William Golding"),
    ("Jane Eyre", "Charlotte Brontë"),
    ("Wuthering Heights", "Emily Brontë"),
    ("Moby-Dick", "Herman Melville"),
    ("War and Peace", "Leo Tolstoy"),
    ("Crime and Punishment", "Fyodor Dostoevsky"),
    ("The Brothers Karamazov", "Fyodor Dostoevsky"),
    ("Anna Karenina", "Leo Tolstoy"),
    ("The Divine Comedy", "Dante Alighieri"),
    ("Don Quixote", "Miguel de Cervantes"),
    ("Hamlet", "William Shakespeare"),
    ("Macbeth", "William Shakespeare"),
    ("Romeo and Juliet", "William Shakespeare"),
    ("The Odyssey", "Homer"),
    ("The Iliad", "Homer"),
    ("Les Misérables", "Victor Hugo"),
    ("The Count of Monte Cristo", "Alexandre Dumas"),
    ("The Three Musketeers", "Alexandre Dumas"),
    ("A Tale of Two Cities", "Charles Dickens"),
    ("Great Expectations", "Charles Dickens"),
    ("Oliver Twist", "Charles Dickens"),
    ("David Copperfield", "Charles Dickens"),
    ("Frankenstein", "Mary Shelley"),
    ("Dracula", "Bram Stoker"),
    ("The Picture of Dorian Gray", "Oscar Wilde"),
    ("Alice's Adventures in Wonderland", "Lewis Carroll"),
    ("Through the Looking-Glass", "Lewis Carroll"),
    ("The Chronicles of Narnia: The Lion, the Witch and the Wardrobe", "C.S. Lewis"),
    ("The Chronicles of Narnia: Prince Caspian", "C.S. Lewis"),
    ("The Chronicles of Narnia: The Voyage of the Dawn Treader", "C.S. Lewis"),
    ("The Chronicles of Narnia: The Silver Chair", "C.S. Lewis"),
    ("The Chronicles of Narnia: The Horse and His Boy", "C.S. Lewis"),
    ("The Chronicles of Narnia: The Magician's Nephew", "C.S. Lewis"),
    ("The Chronicles of Narnia: The Last Battle", "C.S. Lewis"),
    ("Harry Potter and the Philosopher's Stone", "J.K. Rowling"),
    ("Harry Potter and the Chamber of Secrets", "J.K. Rowling"),
    ("Harry Potter and the Prisoner of Azkaban", "J.K. Rowling"),
    ("Harry Potter and the Goblet of Fire", "J.K. Rowling"),
    ("Harry Potter and the Order of the Phoenix", "J.K. Rowling"),
    ("Harry Potter and the Half-Blood Prince", "J.K. Rowling"),
    ("Harry Potter and the Deathly Hallows", "J.K. Rowling"),
    ("The Da Vinci Code", "Dan Brown"),
    ("Angels & Demons", "Dan Brown"),
    ("The Girl with the Dragon Tattoo", "Stieg Larsson"),
    ("The Girl Who Played with Fire", "Stieg Larsson"),
    ("The Girl Who Kicked the Hornet's Nest", "Stieg Larsson"),
    ("Gone Girl", "Gillian Flynn"),
    ("The Silent Patient", "Alex Michaelides"),
    ("Where the Crawdads Sing", "Delia Owens"),
    ("Educated", "Tara Westover"),
    ("Becoming", "Michelle Obama"),
    ("Sapiens: A Brief History of Humankind", "Yuval Noah Harari"),
    ("Homo Deus: A Brief History of Tomorrow", "Yuval Noah Harari"),
    ("21 Lessons for the 21st Century", "Yuval Noah Harari"),
    ("Atomic Habits", "James Clear"),
    ("The Subtle Art of Not Giving a F*ck", "Mark Manson"),
    ("Can't Hurt Me", "David Goggins"),
    ("The Body Keeps the Score", "Bessel van der Kolk"),
    ("Man's Search for Meaning", "Viktor E. Frankl"),
    ("Meditations", "Marcus Aurelius"),
    ("The Alchemist", "Paulo Coelho"),
    ("The Little Prince", "Antoine de Saint-Exupéry"),
    ("Jonathan Livingston Seagull", "Richard Bach"),
    ("The Prophet", "Kahlil Gibran"),
    ("Siddhartha", "Hermann Hesse"),
    ("Steppenwolf", "Hermann Hesse"),
    ("The Stranger", "Albert Camus"),
    ("The Plague", "Albert Camus"),
    ("The Trial", "Franz Kafka"),
    ("The Metamorphosis", "Franz Kafka"),
    ("The Castle", "Franz Kafka"),
    ("Brave New World", "Aldous Huxley"),
    ("Fahrenheit 451", "Ray Bradbury"),
    ("The Handmaid's Tale", "Margaret Atwood"),
    ("The Testaments", "Margaret Atwood"),
    ("Never Let Me Go", "Kazuo Ishiguro"),
    ("Klara and the Sun", "Kazuo Ishiguro"),
    ("The Road", "Cormac McCarthy"),
    ("Blood Meridian", "Cormac McCarthy"),
    ("No Country for Old Men", "Cormac McCarthy"),
    ("All the Pretty Horses", "Cormac McCarthy"),
    ("The Shining", "Stephen King"),
    ("It", "Stephen King"),
    ("The Stand", "Stephen King"),
    ("Misery", "Stephen King"),
    ("Carrie", "Stephen King"),
    ("Pet Sematary", "Stephen King"),
    ("The Green Mile", "Stephen King"),
    ("11/22/63", "Stephen King"),
    ("Dune", "Frank Herbert"),
    ("Foundation", "Isaac Asimov"),
    ("Foundation and Empire", "Isaac Asimov"),
    ("Second Foundation", "Isaac Asimov"),
    ("I, Robot", "Isaac Asimov"),
    ("The Foundation's Edge", "Isaac Asimov"),
    ("Foundation and Earth", "Isaac Asimov"),
    ("Neuromancer", "William Gibson"),
    ("Count Zero", "William Gibson"),
    ("Mona Lisa Overdrive", "William Gibson"),
    ("Snow Crash", "Neal Stephenson"),
    ("The Diamond Age", "Neal Stephenson"),
    ("Cryptonomicon", "Neal Stephenson"),
    ("Ready Player One", "Ernest Cline"),
    ("Ready Player Two", "Ernest Cline"),
    ("The Martian", "Andy Weir"),
    ("Project Hail Mary", "Andy Weir"),
    ("Artemis", "Andy Weir"),
    ("Ender's Game", "Orson Scott Card"),
    ("Speaker for the Dead", "Orson Scott Card"),
    ("Xenocide", "Orson Scott Card"),
    ("Children of the Mind", "Orson Scott Card"),
    ("The Name of the Wind", "Patrick Rothfuss"),
    ("The Wise Man's Fear", "Patrick Rothfuss"),
    ("The Way of Kings", "Brandon Sanderson"),
    ("Words of Radiance", "Brandon Sanderson"),
    ("Oathbringer", "Brandon Sanderson"),
    ("Rhythm of War", "Brandon Sanderson"),
    ("Mistborn: The Final Empire", "Brandon Sanderson"),
    ("Mistborn: The Well of Ascension", "Brandon Sanderson"),
    ("Mistborn: The Hero of Ages", "Brandon Sanderson"),
    ("The Final Empire", "Brandon Sanderson"),
    ("The Well of Ascension", "Brandon Sanderson"),
    ("The Hero of Ages", "Brandon Sanderson"),
    ("Elantris", "Brandon Sanderson"),
    ("Warbreaker", "Brandon Sanderson"),
    ("The Rithmatist", "Brandon Sanderson"),
    ("Skyward", "Brandon Sanderson"),
    ("Starsight", "Brandon Sanderson"),
    ("Cytonic", "Brandon Sanderson"),
    ("Defiant", "Brandon Sanderson"),
]

# ============================================================================
# PUBLISHERS, SUPPLIERS, CATEGORIES
# ============================================================================

PUBLISHERS = [
    ("Penguin Random House", "https://www.penguinrandomhouse.com"),
    ("HarperCollins Publishers", "https://www.harpercollins.com"),
    ("Simon & Schuster", "https://www.simonandschuster.com"),
    ("Macmillan Publishers", "https://www.macmillan.com"),
    ("Hachette Book Group", "https://www.hachettebookgroup.com"),
    ("Scholastic Corporation", "https://www.scholastic.com"),
    ("Wiley", "https://www.wiley.com"),
    ("Oxford University Press", "https://global.oup.com"),
    ("Cambridge University Press", "https://www.cambridge.org"),
    ("Springer Nature", "https://www.springernature.com"),
    ("Elsevier", "https://www.elsevier.com"),
    ("Pearson", "https://www.pearson.com"),
    ("McGraw-Hill Education", "https://www.mheducation.com"),
    ("Cengage Learning", "https://www.cengage.com"),
    ("Bloomsbury Publishing", "https://www.bloomsbury.com"),
    ("Pan Macmillan", "https://www.panmacmillan.com"),
    ("Orbit Books", "https://www.orbitbooks.net"),
    ("Gollancz", "https://www.gollancz.co.uk"),
    ("Tor Books", "https://www.tor.com"),
    ("DAW Books", "https://www.dawbooks.com"),
    ("Baen Books", "https://www.baen.com"),
    ("Subterranean Press", "https://www.subterraneanpress.com"),
    ("Vintage Books", "https://www.vintagebooks.com"),
    ("Anchor Books", "https://www.anchorbooks.com"),
    ("Everyman's Library", "https://www.everymanslibrary.com"),
    ("Modern Library", "https://www.modernlibrary.com"),
    ("Library of America", "https://www.loa.org"),
    ("Folio Society", "https://www.foliosociety.com"),
    ("Easton Press", "https://www.eastonpress.com"),
    ("Franklin Library", "https://www.franklinlibrary.com"),
]

SUPPLIERS = [
    ("Ingram Content Group", "https://www.ingramcontent.com"),
    ("Baker & Taylor", "https://www.bakertaylor.com"),
    ("Bookazine", "https://www.bookazine.com"),
    ("Gardners Books", "https://www.gardners.com"),
    ("Bertrams", "https://www.bertrams.com"),
    ("Nielsen BookData", "https://www.nielsenbookdata.com"),
    ("Publishers Group West", "https://www.pgw.com"),
    ("Perseus Distribution", "https://www.perseusdistribution.com"),
    ("Independent Publishers Group", "https://www.ipgbook.com"),
    ("National Book Network", "https://www.nbnbooks.com"),
    ("Pathway Book Service", "https://www.pathwaybook.com"),
    ("Midpoint Trade Books", "https://www.midpointtrade.com"),
    ("Two Rivers Distribution", "https://www.tworiversdistribution.com"),
    ("Consortium Book Sales", "https://www.cbsd.com"),
    ("Small Press Distribution", "https://www.spdbooks.org"),
    ("AK Press", "https://www.akpress.org"),
    ("PM Press", "https://www.pmpress.org"),
    ("Verso Books", "https://www.versobooks.com"),
    ("Haymarket Books", "https://www.haymarketbooks.org"),
    ("Seven Stories Press", "https://www.sevenstories.com"),
]

CATEGORIES = [
    ("Fiction", None),
    ("Non-Fiction", None),
    ("Science Fiction & Fantasy", "Fiction"),
    ("Fantasy", "Science Fiction & Fantasy"),
    ("Science Fiction", "Science Fiction & Fantasy"),
    ("Dystopian", "Science Fiction & Fantasy"),
    ("Space Opera", "Science Fiction & Fantasy"),
    ("Cyberpunk", "Science Fiction & Fantasy"),
    ("Mystery & Thriller", "Fiction"),
    ("Mystery", "Mystery & Thriller"),
    ("Thriller", "Mystery & Thriller"),
    ("Crime", "Mystery & Thriller"),
    ("Spy Fiction", "Mystery & Thriller"),
    ("Romance", "Fiction"),
    ("Contemporary Romance", "Romance"),
    ("Historical Romance", "Romance"),
    ("Erotic Romance", "Romance"),
    ("Literary Fiction", "Fiction"),
    ("Classic Literature", "Fiction"),
    ("Historical Fiction", "Fiction"),
    ("Young Adult", "Fiction"),
    ("YA Fantasy", "Young Adult"),
    ("YA Dystopian", "Young Adult"),
    ("YA Contemporary", "Young Adult"),
    ("Children's Books", "Fiction"),
    ("Middle Grade", "Children's Books"),
    ("Chapter Books", "Children's Books"),
    ("Picture Books", "Children's Books"),
    ("Business & Economics", "Non-Fiction"),
    ("Personal Finance", "Business & Economics"),
    ("Investing", "Business & Economics"),
    ("Entrepreneurship", "Business & Economics"),
    ("Management", "Business & Economics"),
    ("Leadership", "Business & Economics"),
    ("Marketing", "Business & Economics"),
    ("Self-Help & Psychology", "Non-Fiction"),
    ("Self-Help", "Self-Help & Psychology"),
    ("Psychology", "Self-Help & Psychology"),
    ("Relationships", "Self-Help & Psychology"),
    ("Parenting", "Self-Help & Psychology"),
    ("Mindfulness & Meditation", "Self-Help & Psychology"),
    ("Spirituality", "Self-Help & Psychology"),
    ("Health & Fitness", "Non-Fiction"),
    ("Nutrition", "Health & Fitness"),
    ("Exercise", "Health & Fitness"),
    ("Mental Health", "Health & Fitness"),
    ("Science & Technology", "Non-Fiction"),
    ("Computer Science", "Science & Technology"),
    ("Programming", "Computer Science"),
    ("Algorithms", "Computer Science"),
    ("Machine Learning", "Computer Science"),
    ("Artificial Intelligence", "Computer Science"),
    ("Data Science", "Computer Science"),
    ("Physics", "Science & Technology"),
    ("Biology", "Science & Technology"),
    ("Chemistry", "Science & Technology"),
    ("Mathematics", "Science & Technology"),
    ("History", "Non-Fiction"),
    ("World History", "History"),
    ("Military History", "History"),
    ("Biography & Memoir", "Non-Fiction"),
    ("Autobiography", "Biography & Memoir"),
    ("Memoir", "Biography & Memoir"),
    ("Politics & Social Sciences", "Non-Fiction"),
    ("Political Science", "Politics & Social Sciences"),
    ("Sociology", "Politics & Social Sciences"),
    ("Economics", "Politics & Social Sciences"),
    ("Philosophy", "Non-Fiction"),
    ("Religion", "Non-Fiction"),
    ("Art & Photography", "Non-Fiction"),
    ("Design", "Art & Photography"),
    ("Architecture", "Art & Photography"),
    ("Music", "Art & Photography"),
    ("Film & Television", "Art & Photography"),
    ("Travel", "Non-Fiction"),
    ("Cooking, Food & Wine", "Non-Fiction"),
    ("Cookbooks", "Cooking, Food & Wine"),
    ("Education", "Non-Fiction"),
    ("Reference", "Non-Fiction"),
    ("Dictionaries", "Reference"),
    ("Encyclopedias", "Reference"),
]

# ============================================================================
# SLOVENIAN TRANSLATIONS (key titles)
# ============================================================================

SI_TRANSLATIONS = {
    "The Psychology of Money": ("Psihologija denarja", "Morgan Housel razkriva skrivnostno psihologijo bogastva."),
    "The Intelligent Investor": ("Pameten naložbenik", "Klasična knjiga o vrednostnem naložbanju."),
    "Rich Dad Poor Dad": ("Bogati oče, revni oče", "Robert Kiyosaki o finančni izobraževanju."),
    "The 4-Hour Workweek": ("4-urna delovna teden", "Tim Ferriss o begonnenju življenja po lastnih merilih."),
    "Atomic Habits": ("Atomske naveze", "James Clear o majhnih spremembah, ki privedejo do velikih rezultatov."),
    "The Subtle Art of Not Giving a F*ck": ("Subliminalna umetnost, da ne maram", "Mark Manson o vrednotah in prioritetah."),
    "Think and Grow Rich": ("Misli in postajaj bogat", "Napoleon Hillova klasična knjiga o uspehu."),
    "The 7 Habits of Highly Effective People": ("7 navad zelo učinkovitih ljudi", "Stephen Covey o osebni učinkovitosti."),
    "How to Win Friends and Influence People": ("Kako pridobiti prijatelje in vplivati na ljudi", "Dale Carnegie o komunikaciji."),
    "The Power of Habit": ("Moč navade", "Charles Duhigg o znanosti navad."),
    "Deep Work": ("Globoko delo", "Cal Newport o fokusiranem uspehu."),
    "The Alchemist": ("Alkemist", "Paulo Coelho o iskanju osebne legendi."),
    "The Little Prince": ("Mali princ", "Antoine de Saint-Exupéry o pomembnih stvareh v življenju."),
    "Sapiens: A Brief History of Humankind": ("Sapiens: Kratka zgodovina človeštva", "Yuval Noah Harari o zgodovini človeka."),
    "Homo Deus: A Brief History of Tomorrow": ("Homo Deus: Kratka zgodovina jutri", "Yuval Noah Harari o prihodnosti človeštva."),
    ("21 Lessons for the 21st Century"): ("21 lekcij za 21. stoletje", "Yuval Noah Harari o izzivih sodobnega sveta."),
    ("1984"): ("1984", "George Orwellova distopija o totalitarizmu."),
    ("Animal Farm"): ("Živalska kmetija", "George Orwellova alegorija o revoluciji."),
    ("Brave New World"): ("Lepi novi svet", "Aldous Huxleyova distopija o družbi."),
    ("Fahrenheit 451"): ("Fahrenheit 451", "Ray Bradbury o knjigah in cenzuri."),
    ("The Handmaid's Tale"): ("Pripoved sluškinje", "Margaret Atwoodova distopija."),
    ("The Great Gatsby"): ("Veliki Gatsby", "F. Scott Fitzgerald o ameriškem sanu."),
    ("To Kill a Mockingbird"): ("Ubistvo kosovirja", "Harper Lee o rasizmu in sodobi."),
    ("Pride and Prejudice"): ("Ponos in prestrašnost", "Jane Austenova klasična ljubezenska zgodba."),
    ("The Catcher in the Rye"): ("Lovec v žitu", "J.D. Salinger o mladostništvu."),
    ("One Hundred Years of Solitude"): ("Sto let samote", "Gabriel García Márquez o magičnem realizmu."),
    ("The Hobbit"): ("Hobit", "J.R.R. Tolkien o Bilbu Begginsu."),
    ("The Fellowship of the Ring"): ("Družina prstena", "Prvi del Gospodarja prstanov."),
    ("The Two Towers"): ("Dva stolpa", "Drugi del Gospodarja prstanov."),
    ("The Return of the King"): ("Kralj se vrača", "Tretji del Gospodarja prstanov."),
    ("Dune"): ("Dune", "Frank Herbertova znanstvenofantastična epika."),
    ("The Hunger Games"): ("Igre žrebanja", "Suzanne Collins o distopični družbi."),
    ("A Game of Thrones"): ("Igra prestolov", "George R. R. Martin o'epični fantaziji."),
    ("Harry Potter and the Philosopher's Stone"): ("Harry Potter in filozofski kamen", "J.K. Rowling o mladem čarovniku."),
    ("The Name of the Wind"): ("Ime vetra", "Patrick Rothfuss o Kvothu."),
    ("The Way of Kings"): ("Pot kraljev", "Brandon Sanderson o Stormlight arhivu."),
    ("Mistborn: The Final Empire"): ("Mistborn: Zadnje cesarstvo", "Brandon Sanderson o alomaniji."),
    ("The Witcher: The Last Wish"): ("Vedmak: Zadnja želja", "Andrzej Sapkowski o Wiedzminu."),
    ("Fifty Shades of Grey"): ("Petdeset odtenkov sive", "E.L. James o erotični romani."),
    ("Stormbreaker"): ("Burja", "Anthony Horowitz o Alexu Riderju."),
    ("Five on a Treasure Island"): ("Petje na otoku zaklada", "Enid Blyton o Petih prijateljih."),
    ("Beast Quest: Ferno the Fire Dragon"): ("Beast Quest: Ferno, ogenjski zmaj", "Adam Blade o avanturah."),
}

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def generate_isbn13() -> str:
    """Generate a valid ISBN-13."""
    # Start with 978 or 979
    prefix = random.choice(["978", "979"])
    # 9 random digits
    digits = [int(d) for d in prefix] + [random.randint(0, 9) for _ in range(9)]
    # Calculate check digit
    total = sum(d * (1 if i % 2 == 0 else 3) for i, d in enumerate(digits))
    check = (10 - (total % 10)) % 10
    digits.append(check)
    return "".join(str(d) for d in digits)

def generate_sku(title: str, author: str, index: int) -> str:
    """Generate internal SKU."""
    # First 3 letters of title + first 3 of author + index
    t = "".join(c for c in title if c.isalnum())[:3].upper()
    a = "".join(c for c in author.split()[-1] if c.isalnum())[:3].upper()
    return f"{t}{a}{index:05d}"

def estimate_pages(title: str, category: str) -> int:
    """Estimate page count based on title/category."""
    base_pages = {
        "Fantasy": random.randint(350, 800),
        "Science Fiction": random.randint(300, 600),
        "Mystery & Thriller": random.randint(280, 450),
        "Romance": random.randint(300, 400),
        "Literary Fiction": random.randint(300, 500),
        "Young Adult": random.randint(250, 450),
        "Children's Books": random.randint(100, 300),
        "Business & Economics": random.randint(250, 400),
        "Personal Finance": random.randint(200, 350),
        "Investing": random.randint(250, 450),
        "Self-Help & Psychology": random.randint(200, 350),
        "Self-Help": random.randint(200, 300),
        "Psychology": random.randint(250, 400),
        "Health & Fitness": random.randint(200, 350),
        "Science & Technology": random.randint(300, 600),
        "Programming": random.randint(400, 800),
        "Machine Learning": random.randint(400, 700),
        "History": random.randint(350, 700),
        "Biography & Memoir": random.randint(300, 500),
        "Philosophy": random.randint(250, 500),
        "Classic Literature": random.randint(300, 800),
    }
    return base_pages.get(category, random.randint(200, 400))

def estimate_price_cents(pages: int, format_: str, is_popular: bool = False) -> int:
    """Estimate price in cents (EUR)."""
    base_price = 0
    if format_ == "hardcover":
        base_price = 2500 + (pages * 2)  # 25€ + pages factor
    elif format_ == "paperback":
        base_price = 1200 + (pages * 1.5)
    elif format_ == "ebook":
        base_price = 800 + (pages * 1)
    elif format_ == "audiobook":
        base_price = 1500 + (pages * 2)
    else:
        base_price = 1500 + (pages * 1.5)
    
    if is_popular:
        base_price *= 1.2
    
    # Round to nearest 50 cents
    return int(round(base_price / 50) * 50)

def get_category_for_book(title: str, author: str) -> str:
    """Determine category based on title/author."""
    title_lower = title.lower()
    
    # Fantasy series
    if any(s in title_lower for s in ["witcher", "wiedzmin", "hobbit", "lord of the rings", "game of thrones", "a song of ice and fire", "mistborn", "stormlight", "name of the wind", "kingkiller"]):
        return "Fantasy"
    if author.lower() in ["brandon sanderson", "patrick rothfuss", "george r. r. martin", "j.r.r. tolkien", "andrzej sapkowski"]:
        return "Fantasy"
    
    # Sci-fi
    if any(s in title_lower for s in ["dune", "foundation", "ender", "martian", "project hail mary", "neuromancer", "snow crash", "ready player one", "hyperion"]):
        return "Science Fiction"
    if author.lower() in ["frank herbert", "isaac asimov", "orson scott card", "andy weir", "william gibson", "neal stephenson", "ernest cline"]:
        return "Science Fiction"
    
    # YA Dystopian
    if any(s in title_lower for s in ["hunger games", "divergent", "maze runner", "the giver"]):
        return "YA Dystopian"
    if author.lower() == "suzanne collins":
        return "YA Dystopian"
    
    # Mystery/Thriller
    if any(s in title_lower for s in ["girl with the dragon tattoo", "gone girl", "silent patient", "da vinci code", "angels & demons"]):
        return "Mystery"
    if author.lower() in ["gillian flynn", "alex michaelides", "dan brown", "stieg larsson"]:
        return "Mystery"
    
    # Spy
    if any(s in title_lower for s in ["alex rider", "stormbreaker", "point blanc", "skeleton key", "eagle strike", "scorpia", "ark angel", "snakehead", "crocodile tears", "scorpia rising", "nightshade"]):
        return "Spy Fiction"
    if author.lower() == "anthony horowitz":
        return "Spy Fiction"
    
    # Romance/Erotic
    if any(s in title_lower for s in ["fifty shades", "grey:", "darker:", "freed:"]):
        return "Erotic Romance"
    if author.lower() == "e.l. james":
        return "Erotic Romance"
    
    # Children/Middle Grade
    if any(s in title_lower for s in ["beast quest", "ferno", "sepron", "arcta", "tagus", "nanook", "epos", "zepha", "claw", "soltra", "vipero"]):
        return "Middle Grade"
    if author.lower() == "adam blade":
        return "Middle Grade"
    
    if any(s in title_lower for s in ["five on a", "five go", "five run", "famous five"]):
        return "Middle Grade"
    if author.lower() == "enid blyton":
        return "Middle Grade"
    
    # Harry Potter
    if "harry potter" in title_lower:
        return "YA Fantasy"
    if author.lower() == "j.k. rowling":
        return "YA Fantasy"
    
    # Narnia
    if "narnia" in title_lower:
        return "Children's Books"
    if author.lower() == "c.s. lewis":
        return "Children's Books"
    
    # Classic literature
    if author.lower() in ["george orwell", "aldous huxley", "ray bradbury", "jane austen", "f. scott fitzgerald", "harper lee", "charles dickens", "leo tolstoy", "fyodor dostoevsky", "herman melville", "victor hugo", "alexandre dumas", "dante alighieri", "miguel de cervantes", "william shakespeare", "homer", "oscar wilde", "lewis carroll", "mary shelley", "bram stoker", "emily brontë", "charlotte brontë", "william golding", "j.d. salinger", "gabriel garcía márquez", "franz kafka", "albert camus", "hermann hesse", "antoine de saint-exupéry", "kahlil gibran", "richard bach", "paulo coelho"]:
        return "Classic Literature"
    
    # Non-fiction categories based on keywords
    if any(k in title_lower for k in ["money", "rich", "poor dad", "millionaire", "investing", "stock", "financial", "economics", "trading", "wealth", "cashflow"]):
        return "Personal Finance"
    
    if any(k in title_lower for k in ["habit", "psychology", "mindset", "happiness", "success", "power of", "think and grow", "atomic", "subtle art", "7 habits", "how to win", "influence", "negotiate", "persuasion", "procrastinat", "productivity", "getting things done", "deep work", "focus", "grit", "resilience"]):
        return "Self-Help"
    
    if any(k in title_lower for k in ["algorithm", "programming", "code", "software", "machine learning", "artificial intelligence", "data science", "computer", "system design", "coding interview", "refactoring", "clean code", "design patterns", "domain-driven"]):
        return "Programming"
    
    if any(k in title_lower for k in ["business", "entrepreneur", "startup", "management", "leadership", "marketing", "strategy", "execution", "e-myth", "good to great", "built to last", "blue ocean", "zero to one", "lean", "agile", "scrum"]):
        return "Entrepreneurship"
    
    if any(k in title_lower for k in ["history", "biography", "memoir", "autobiography", "life of", "story of", "diary", "letters"]):
        return "Biography & Memoir"
    
    if any(k in title_lower for k in ["philosophy", "stoic", "meditations", "meaning", "ethics", "logic", "metaphysics"]):
        return "Philosophy"
    
    if any(k in title_lower for k in ["science", "physics", "biology", "chemistry", "mathematics", "universe", "cosmos", "evolution", "gene", "brain", "neuroscience"]):
        return "Science & Technology"
    
    if any(k in title_lower for k in ["diet", "nutrition", "fitness", "exercise", "health", "body", "food", "cook", "recipe"]):
        return "Health & Fitness"
    
    # Default
    return "Literary Fiction"

def get_format_for_book(title: str, category: str) -> str:
    """Determine format."""
    # Some books only in certain formats
    if "audiobook" in title.lower():
        return "audiobook"
    if category in ["Programming", "Computer Science", "Algorithms", "Machine Learning", "Data Science"]:
        return random.choice(["paperback", "ebook", "hardcover"])
    if category in ["Children's Books", "Picture Books", "Middle Grade", "Chapter Books"]:
        return random.choice(["hardcover", "paperback"])
    if category in ["Classic Literature"]:
        return random.choice(["hardcover", "paperback", "ebook"])
    return random.choice(["hardcover", "paperback", "ebook"])

def get_si_translation(title: str) -> tuple:
    """Get Slovenian translation for title."""
    if title in SI_TRANSLATIONS:
        return SI_TRANSLATIONS[title]
    
    # Generate generic translation placeholder
    si_title = f"[SI] {title}"
    si_desc = f"Slovenski prevod knjige: {title}."
    return (si_title, si_desc)

def get_publisher_for_category(category: str) -> str:
    """Map category to appropriate publisher."""
    category_publishers = {
        "Fantasy": ["Tor Books", "Orbit Books", "Gollancz", "DAW Books", "Baen Books", "Subterranean Press", "HarperCollins Publishers", "Penguin Random House"],
        "Science Fiction": ["Tor Books", "Orbit Books", "Gollancz", "Baen Books", "HarperCollins Publishers", "Penguin Random House"],
        "Mystery": ["Penguin Random House", "HarperCollins Publishers", "Simon & Schuster", "Macmillan Publishers"],
        "Spy Fiction": ["Penguin Random House", "HarperCollins Publishers", "Simon & Schuster"],
        "YA Fantasy": ["Scholastic Corporation", "Bloomsbury Publishing", "Penguin Random House"],
        "YA Dystopian": ["Scholastic Corporation", "Penguin Random House"],
        "Middle Grade": ["Scholastic Corporation", "Penguin Random House", "HarperCollins Publishers"],
        "Children's Books": ["Scholastic Corporation", "Penguin Random House"],
        "Classic Literature": ["Penguin Random House", "Vintage Books", "Anchor Books", "Everyman's Library", "Modern Library", "Library of America", "Folio Society", "Oxford University Press", "Cambridge University Press"],
        "Personal Finance": ["Penguin Random House", "HarperCollins Publishers", "Simon & Schuster", "Wiley"],
        "Investing": ["Wiley", "McGraw-Hill Education", "Penguin Random House"],
        "Entrepreneurship": ["HarperCollins Publishers", "Penguin Random House", "Simon & Schuster", "Wiley"],
        "Self-Help": ["Penguin Random House", "HarperCollins Publishers", "Simon & Schuster", "Haymarket Books"],
        "Psychology": ["Penguin Random House", "HarperCollins Publishers", "Wiley", "Oxford University Press"],
        "Programming": ["O'Reilly Media", "Manning Publications", "Addison-Wesley", "Wiley", "Springer Nature", "Packt Publishing"],
        "Machine Learning": ["Springer Nature", "Wiley", "Manning Publications", "O'Reilly Media", "MIT Press"],
        "Science & Technology": ["Springer Nature", "Elsevier", "Wiley", "Oxford University Press", "Cambridge University Press", "MIT Press"],
        "Biography & Memoir": ["Penguin Random House", "HarperCollins Publishers", "Simon & Schuster", "Macmillan Publishers"],
        "Philosophy": ["Penguin Random House", "Oxford University Press", "Cambridge University Press", "Routledge"],
        "Health & Fitness": ["Penguin Random House", "HarperCollins Publishers", "Simon & Schuster"],
        "Erotic Romance": ["Penguin Random House", "Simon & Schuster"],
        "Literary Fiction": ["Penguin Random House", "HarperCollins Publishers", "Farrar, Straus and Giroux", "Knopf"],
    }
    
    pubs = category_publishers.get(category, ["Penguin Random House", "HarperCollins Publishers", "Simon & Schuster"])
    return random.choice(pubs)

# ============================================================================
# MAIN GENERATION
# ============================================================================

def generate_all_books() -> List[Dict]:
    """Generate complete book dataset."""
    all_books = []
    
    # Combine all book sources
    all_sources = []
    all_sources.extend([(t, a, "user") for t, a in USER_BOOKS])
    all_sources.extend([(t, a, "witcher") for t, a in WITCHER_BOOKS])
    all_sources.extend([(t, a, "dune") for t, a in DUNE_BOOKS])
    all_sources.extend([(t, a, "hunger_games") for t, a in HUNGER_GAMES_BOOKS])
    all_sources.extend([(t, a, "got") for t, a in GOT_BOOKS])
    all_sources.extend([(t, a, "lotr") for t, a in LOTR_BOOKS])
    all_sources.extend([(t, a, "beast_quest") for t, a in BEAST_QUEST_BOOKS])
    all_sources.extend([(t, a, "fifty_shades") for t, a in FIFTY_SHADES_BOOKS])
    all_sources.extend([(t, a, "alex_rider") for t, a in ALEX_RIDER_BOOKS])
    all_sources.extend([(t, a, "famous_five") for t, a in FAMOUS_FIVE_BOOKS])
    all_sources.extend([(t, a, "additional") for t, a in ADDITIONAL_BOOKS])
    
    # Remove duplicates (by title)
    seen_titles = set()
    unique_books = []
    for title, author, source in all_sources:
        key = title.lower().strip()
        if key not in seen_titles:
            seen_titles.add(key)
            unique_books.append((title, author, source))
    
    print(f"Unique books after deduplication: {len(unique_books)}")
    
    # Generate data for each book
    for idx, (title, author, source) in enumerate(unique_books):
        category = get_category_for_book(title, author)
        format_ = get_format_for_book(title, category)
        pages = estimate_pages(title, category)
        is_popular = source in ["witcher", "dune", "hunger_games", "got", "lotr", "harry potter", "additional"]
        price_cents = estimate_price_cents(pages, format_, is_popular)
        publisher = get_publisher_for_category(category)
        supplier = random.choice(SUPPLIERS)[0]
        
        # ISBN and SKU
        isbn = generate_isbn13()
        sku = generate_sku(title, author, idx)
        
        # Edition
        edition = None
        if "edition" in title.lower() or "revised" in title.lower() or "anniversary" in title.lower():
            edition = "Revised"
        elif source in ["witcher", "dune", "got", "lotr"] and idx > 0:
            edition = "Standard"
        
        # Publication year (estimate)
        if author.lower() in ["george orwell", "aldous huxley", "ray bradbury", "j.r.r. tolkien", "c.s. lewis", "jane austen", "charles dickens", "leo tolstoy", "fyodor dostoevsky", "herman melville", "victor hugo", "alexandre dumas", "mark twain", "ernest hemingway", "f. scott fitzgerald"]:
            pub_year = random.randint(1900, 1960)
        elif author.lower() in ["j.k. rowling"]:
            pub_year = random.randint(1997, 2007)
        elif author.lower() in ["suzanne collins", "veronica roth", "james dashner"]:
            pub_year = random.randint(2008, 2015)
        elif source in ["witcher"]:
            pub_year = random.randint(1992, 2013)
        elif source in ["dune"]:
            pub_year = random.randint(1965, 1985)
        elif source in ["got"]:
            pub_year = random.randint(1996, 2011)
        elif source in ["lotr"]:
            pub_year = random.randint(1937, 1955)
        elif source in ["beast_quest", "alex_rider", "famous_five"]:
            pub_year = random.randint(2000, 2015)
        elif source in ["fifty_shades"]:
            pub_year = random.randint(2011, 2012)
        else:
            pub_year = random.randint(1990, 2023)
        
        # Language (original) - use 'en' for all books since our DB only has EU languages seeded
        if author.lower() in ["andrzej sapkowski"]:
            lang = "en"  # Polish original, but we store as 'en' since 'pl' not in languages table
        else:
            lang = "en"
        
        # Weight and dimensions
        if format_ == "hardcover":
            weight = pages * 2 + 200
            dim = f"{random.randint(130, 160)}x{random.randint(200, 240)}x{random.randint(25, 45)} mm"
        elif format_ == "paperback":
            weight = pages * 1.5 + 100
            dim = f"{random.randint(110, 140)}x{random.randint(170, 210)}x{random.randint(15, 30)} mm"
        else:
            weight = 0
            dim = "Digital"
        
        # Description
        descriptions = {
            "user": f"A practical guide on {title.lower()} by {author}. Essential reading for personal and professional growth.",
            "witcher": f"Part of The Witcher saga by Andrzej Sapkowski. Follow Geralt of Rivia in a world of monsters and magic.",
            "dune": f"Frank Herbert's science fiction masterpiece. Political intrigue and ecology on the desert planet Arrakis.",
            "hunger_games": f"Suzanne Collins' dystopian thriller. Katniss Everdeen fights for survival in the Hunger Games.",
            "got": f"George R.R. Martin's epic fantasy. Noble houses vie for the Iron Throne in Westeros.",
            "lotr": f"J.R.R. Tolkien's foundational fantasy epic. The quest to destroy the One Ring.",
            "beast_quest": f"Adam Blade's adventure series for young readers. Battle beasts and save the kingdom.",
            "fifty_shades": f"E.L. James' erotic romance phenomenon. The complex relationship between Ana and Christian.",
            "alex_rider": f"Anthony Horowitz's spy thriller for young adults. Teenage spy Alex Rider saves the world.",
            "famous_five": f"Enid Blyton's classic children's series. Four children and a dog solve mysteries.",
            "additional": f"Classic work by {author}. {title} is a must-read in its genre.",
        }
        desc = descriptions.get(source, f"Book by {author}: {title}.")
        
        # Slovenian translation
        si_title, si_desc = get_si_translation(title)
        
        book = {
            "isbn": isbn,
            "sku": sku,
            "title": title,
            "author": author,
            "edition": edition,
            "publisher": publisher,
            "supplier": supplier,
            "category": category,
            "publication_year": pub_year,
            "pages": pages,
            "format": format_,
            "language_code": lang,
            "price_cents": price_cents,
            "currency": "EUR",
            "stock_quantity": random.randint(0, 50),
            "weight_grams": weight if weight > 0 else None,
            "dimensions": dim,
            "description": desc,
            "is_active": True,
            "si_title": si_title,
            "si_description": si_desc,
            "source": source,
        }
        all_books.append(book)
    
    # If we need more books, generate synthetic ones
    while len(all_books) < TARGET_BOOK_COUNT:
        idx = len(all_books)
        # Generate synthetic book
        genres = ["Fantasy", "Science Fiction", "Mystery", "Thriller", "Romance", "Historical Fiction", "Young Adult"]
        genre = random.choice(genres)
        fake_title = f"{random.choice(['The', 'A', 'Beyond', 'Into', 'Shadows of', 'Light of', 'Edge of', 'Heart of'])} {random.choice(['Dream', 'Night', 'Dawn', 'Dusk', 'Storm', 'Fire', 'Ice', 'Wind', 'Stone', 'Star', 'Moon', 'Sun', 'Ocean', 'Mountain', 'Valley', 'Forest', 'City', 'World', 'Time', 'Space'])} {random.choice(['Chronicles', 'Saga', 'Legacy', 'Prophecy', 'Journey', 'Quest', 'Adventure', 'Mystery', 'Secret', 'Legend', 'Tale', 'Story'])}"
        fake_author = f"{random.choice(['A.', 'J.', 'M.', 'K.', 'R.', 'S.', 'L.', 'D.', 'C.', 'B.'])} {random.choice(['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Miller', 'Davis', 'Garcia', 'Rodriguez', 'Wilson', 'Martinez', 'Anderson', 'Taylor', 'Thomas', 'Hernandez', 'Moore', 'Martin', 'Jackson', 'Thompson', 'White'])}"
        
        category = genre
        format_ = get_format_for_book(fake_title, category)
        pages = estimate_pages(fake_title, category)
        price_cents = estimate_price_cents(pages, format_)
        publisher = get_publisher_for_category(category)
        supplier = random.choice(SUPPLIERS)[0]
        isbn = generate_isbn13()
        sku = generate_sku(fake_title, fake_author, idx)
        pub_year = random.randint(2000, 2023)
        weight = pages * 1.5 + 100 if format_ != "ebook" else 0
        dim = f"{random.randint(110, 160)}x{random.randint(170, 240)}x{random.randint(15, 45)} mm" if format_ != "ebook" else "Digital"
        desc = f"A {genre.lower()} novel by {fake_author}. {fake_title} explores themes of adventure and discovery."
        si_title = f"[SI] {fake_title}"
        si_desc = f"Slovenski prevod: {desc}"
        
        book = {
            "isbn": isbn,
            "sku": sku,
            "title": fake_title,
            "author": fake_author,
            "edition": None,
            "publisher": publisher,
            "supplier": supplier,
            "category": category,
            "publication_year": pub_year,
            "pages": pages,
            "format": format_,
            "language_code": "en",
            "price_cents": price_cents,
            "currency": "EUR",
            "stock_quantity": random.randint(0, 30),
            "weight_grams": weight if weight > 0 else None,
            "dimensions": dim,
            "description": desc,
            "is_active": True,
            "si_title": si_title,
            "si_description": si_desc,
            "source": "generated",
        }
        all_books.append(book)
    
    return all_books[:TARGET_BOOK_COUNT]

def write_csv_files(books: List[Dict]):
    """Write CSV files for import."""
    import os
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Publishers CSV
    publishers_set = set()
    for b in books:
        publishers_set.add(b["publisher"])
    
    with open(f"{OUTPUT_DIR}/publishers.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "name", "website", "created_at"])
        for i, name in enumerate(sorted(publishers_set), 1):
            website = next((w for n, w in PUBLISHERS if n == name), "https://example.com")
            writer.writerow([i, name, website, datetime.now().isoformat()])
    
    # Create publisher name -> id mapping
    pub_map = {name: i for i, name in enumerate(sorted(publishers_set), 1)}
    
    # Suppliers CSV
    suppliers_set = set()
    for b in books:
        suppliers_set.add(b["supplier"])
    
    with open(f"{OUTPUT_DIR}/suppliers.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "name", "website", "created_at"])
        for i, name in enumerate(sorted(suppliers_set), 1):
            website = next((w for n, w in SUPPLIERS if n == name), "https://example.com")
            writer.writerow([i, name, website, datetime.now().isoformat()])
    
    sup_map = {name: i for i, name in enumerate(sorted(suppliers_set), 1)}
    
    # Categories CSV
    cats_used = set()
    for b in books:
        cats_used.add(b["category"])
    
    # Add parent categories
    all_cats = set()
    for cat in cats_used:
        all_cats.add(cat)
        # Find parent chain
        for cname, parent in CATEGORIES:
            if cname == cat and parent:
                all_cats.add(parent)
    
    with open(f"{OUTPUT_DIR}/categories.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "name", "parent_id", "created_at"])
        cat_list = sorted(all_cats)
        cat_map = {}
        for i, name in enumerate(cat_list, 1):
            parent = None
            for cname, pname in CATEGORIES:
                if cname == name and pname:
                    parent = cat_map.get(pname)
                    break
            writer.writerow([i, name, parent, datetime.now().isoformat()])
            cat_map[name] = i
    
    # Books CSV
    with open(f"{OUTPUT_DIR}/books.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "isbn", "sku", "title", "author", "edition",
            "publisher_id", "supplier_id", "category_id",
            "publication_year", "pages", "format", "language_code",
            "price_cents", "currency", "stock_quantity",
            "weight_grams", "dimensions", "description", "is_active"
        ])
        for b in books:
            writer.writerow([
                b["isbn"], b["sku"], b["title"], b["author"], b["edition"],
                pub_map[b["publisher"]], sup_map[b["supplier"]], cat_map[b["category"]],
                b["publication_year"], b["pages"], b["format"], b["language_code"],
                b["price_cents"], b["currency"], b["stock_quantity"],
                b["weight_grams"], b["dimensions"], b["description"], b["is_active"]
            ])
    
    # Book translations CSV
    with open(f"{OUTPUT_DIR}/book_translations.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["book_isbn", "language_code", "title", "description"])
        for b in books:
            # English (original)
            writer.writerow([b["isbn"], "en", b["title"], b["description"]])
            # Slovenian
            writer.writerow([b["isbn"], "sl", b["si_title"], b["si_description"]])
    
    # Book images CSV (placeholder - one cover per book)
    with open(f"{OUTPUT_DIR}/book_images.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["book_isbn", "image_path", "display_order", "is_primary"])
        for b in books:
            # Generate a plausible image path
            safe_title = "".join(c if c.isalnum() else "_" for c in b["title"][:50])
            image_path = f"/covers/{b['isbn']}_{safe_title}.jpg"
            writer.writerow([b["isbn"], image_path, 0, True])
    
    # Book image translations CSV
    with open(f"{OUTPUT_DIR}/book_image_translations.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["image_id", "language_code", "alt_text"])
        # We'll need to generate image IDs after book_images are imported
        # For now, write a template that can be processed after
        for i, b in enumerate(books, 1):
            writer.writerow([i, "en", f"Cover of {b['title']} by {b['author']}"])
            writer.writerow([i, "sl", f"Ovirka knjige {b['si_title']} avtorja {b['author']}"])
    
    print(f"CSV files written to {OUTPUT_DIR}/")
    print(f"  publishers.csv: {len(publishers_set)} rows")
    print(f"  suppliers.csv: {len(suppliers_set)} rows")
    print(f"  categories.csv: {len(cat_list)} rows")
    print(f"  books.csv: {len(books)} rows")
    print(f"  book_translations.csv: {len(books) * 2} rows")
    print(f"  book_images.csv: {len(books)} rows")
    print(f"  book_image_translations.csv: {len(books) * 2} rows")

def write_import_sql(books: List[Dict]):
    """Write a single SQL import file."""
    import os
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    with open(f"{OUTPUT_DIR}/import_books.sql", "w", encoding="utf-8") as f:
        f.write("-- Bookstore Import SQL\n")
        f.write(f"-- Generated: {datetime.now().isoformat()}\n")
        f.write(f"-- Total books: {len(books)}\n\n")
        
        f.write("BEGIN;\nLOCK TABLE publishers, suppliers, categories, book_images IN SHARE ROW EXCLUSIVE MODE;\n\n")
        
        # Publishers
        publishers_set = sorted(set(b["publisher"] for b in books))
        f.write("-- Publishers\n")
        for i, name in enumerate(publishers_set, 1):
            website = next((w for n, w in PUBLISHERS if n == name), "https://example.com")
            f.write(f"INSERT INTO publishers (id, name, website, created_at) OVERRIDING SYSTEM VALUE VALUES ({i}, '{sql_escape(name)}', '{website}', NOW()) ON CONFLICT (id) DO NOTHING;\n")
        f.write("\n")
        
        # Suppliers
        suppliers_set = sorted(set(b["supplier"] for b in books))
        f.write("-- Suppliers\n")
        for i, name in enumerate(suppliers_set, 1):
            website = next((w for n, w in SUPPLIERS if n == name), "https://example.com")
            f.write(f"INSERT INTO suppliers (id, name, website, created_at) OVERRIDING SYSTEM VALUE VALUES ({i}, '{sql_escape(name)}', '{website}', NOW()) ON CONFLICT (id) DO NOTHING;\n")
        f.write("\n")
        
        # Categories (hierarchical)
        cats_used = set()
        for b in books:
            cats_used.add(b["category"])
        all_cats = set()
        for cat in cats_used:
            all_cats.add(cat)
            for cname, parent in CATEGORIES:
                if cname == cat and parent:
                    all_cats.add(parent)
        
        cat_list = sorted(all_cats)
        cat_map = {}
        f.write("-- Categories\n")
        for i, name in enumerate(cat_list, 1):
            parent = None
            for cname, pname in CATEGORIES:
                if cname == name and pname:
                    parent = cat_map.get(pname)
                    break
            parent_sql = parent if parent else "NULL"
            f.write(f"INSERT INTO categories (id, name, parent_id, created_at) OVERRIDING SYSTEM VALUE VALUES ({i}, '{sql_escape(name)}', {parent_sql}, NOW()) ON CONFLICT (id) DO NOTHING;\n")
            cat_map[name] = i
        f.write("\n")
        
        # Books
        f.write("-- Books\n")
        for b in books:
            pub_id = publishers_set.index(b["publisher"]) + 1
            sup_id = suppliers_set.index(b["supplier"]) + 1
            cat_id = cat_map[b["category"]]
            
            edition = f"'{sql_escape(b['edition'])}'" if b["edition"] else "NULL"
            weight = b["weight_grams"] if b["weight_grams"] else "NULL"
            dimensions = f"'{sql_escape(b['dimensions'])}'" if b["dimensions"] else "NULL"
            
            f.write(f"INSERT INTO books (isbn, sku, title, author, edition, publisher_id, supplier_id, category_id, publication_year, pages, format, language_code, price_cents, currency, stock_quantity, weight_grams, dimensions, description, is_active, created_at, updated_at) VALUES ('{b['isbn']}', '{b['sku']}', '{sql_escape(b['title'])}', '{sql_escape(b['author'])}', {edition}, {pub_id}, {sup_id}, {cat_id}, {b['publication_year']}, {b['pages']}, '{b['format']}', '{b['language_code']}', {b['price_cents']}, '{b['currency']}', {b['stock_quantity']}, {weight}, {dimensions}, '{sql_escape(b['description'])}', {str(b['is_active']).lower()}, NOW(), NOW()) ON CONFLICT (isbn) DO NOTHING;\n")
        f.write("\n")
        
        # Book translations
        f.write("-- Book Translations (EN/SL)\n")
        for b in books:
            f.write(f"INSERT INTO book_translations (book_id, language_code, title, description) SELECT id, 'en', '{sql_escape(b['title'])}', '{sql_escape(b['description'])}' FROM books WHERE isbn = '{b['isbn']}' ON CONFLICT DO NOTHING;\n")
            f.write(f"INSERT INTO book_translations (book_id, language_code, title, description) SELECT id, 'sl', '{sql_escape(b['si_title'])}', '{sql_escape(b['si_description'])}' FROM books WHERE isbn = '{b['isbn']}' ON CONFLICT DO NOTHING;\n")
        f.write("\n")
        
        # Book images
        f.write("-- Book Images\n")
        for i, b in enumerate(books, 1):
            safe_title = "".join(c if c.isalnum() else "_" for c in b["title"][:50])
            image_path = f"/covers/{b['isbn']}_{safe_title}.jpg"
            f.write(f"INSERT INTO book_images (id, book_id, image_path, display_order, is_primary, created_at) OVERRIDING SYSTEM VALUE SELECT {i}, id, '{image_path}', 0, TRUE, NOW() FROM books WHERE isbn = '{b['isbn']}' ON CONFLICT (id) DO NOTHING;\n")
        f.write("\n")
        
        # Book image translations
        f.write("-- Book Image Translations\n")
        for i, b in enumerate(books, 1):
            f.write(f"INSERT INTO book_image_translations (image_id, language_code, alt_text) VALUES ({i}, 'en', 'Cover of {sql_escape(b['title'])} by {sql_escape(b['author'])}') ON CONFLICT DO NOTHING;\n")
            f.write(f"INSERT INTO book_image_translations (image_id, language_code, alt_text) VALUES ({i}, 'sl', 'Ovirka knjige {sql_escape(b['si_title'])} avtorja {sql_escape(b['author'])}') ON CONFLICT DO NOTHING;\n")
        
        f.write("\n-- Advance identity sequences past imported IDs without rewinding them.\n")
        for table in ('publishers', 'suppliers', 'categories', 'book_images'):
            sequence = f"pg_get_serial_sequence('{table}', 'id')::regclass"
            f.write(
                f"SELECT setval({sequence}, GREATEST(MAX(id), pg_sequence_last_value({sequence}))) "
                f"FROM {table} HAVING COUNT(*) > 0;\n"
            )

        f.write("\nCOMMIT;\n")
    
    print(f"SQL import file written to {OUTPUT_DIR}/import_books.sql")

def main():
    print("Generating book data...")
    books = generate_all_books()
    print(f"Generated {len(books)} books")
    
    # Statistics
    categories_count = {}
    formats_count = {}
    publishers_count = {}
    for b in books:
        categories_count[b["category"]] = categories_count.get(b["category"], 0) + 1
        formats_count[b["format"]] = formats_count.get(b["format"], 0) + 1
        publishers_count[b["publisher"]] = publishers_count.get(b["publisher"], 0) + 1
    
    print("\nCategory distribution:")
    for cat, count in sorted(categories_count.items(), key=lambda x: -x[1]):
        print(f"  {cat}: {count}")
    
    print("\nFormat distribution:")
    for fmt, count in sorted(formats_count.items(), key=lambda x: -x[1]):
        print(f"  {fmt}: {count}")
    
    print("\nTop publishers:")
    for pub, count in sorted(publishers_count.items(), key=lambda x: -x[1])[:10]:
        print(f"  {pub}: {count}")
    
    print("\nWriting CSV files...")
    write_csv_files(books)
    
    print("\nWriting SQL import file...")
    write_import_sql(books)
    
    print("\nDone!")

if __name__ == "__main__":
    main()