import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Button } from './ui/button';
import { Card, CardHeader, CardTitle, CardContent } from './ui/card';
import { Badge } from './ui/badge';
import { 
  LogOut, 
  Users, 
  MapPin, 
  Tag, 
  Clock,
  ChevronLeft,
  ChevronRight,
  Search,
  Filter,
  BarChart3
} from 'lucide-react';
import { Input } from './ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const Dashboard = ({ onLogout }) => {
  const [questions, setQuestions] = useState([]);
  const [stats, setStats] = useState({});
  const [loading, setLoading] = useState(true);
  const [currentPage, setCurrentPage] = useState(1);
  const [searchTerm, setSearchTerm] = useState('');
  const [regionFilter, setRegionFilter] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('');
  const itemsPerPage = 10;

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      
      // Use basic auth
      const auth = {
        username: 'admin',
        password: 'ba7a7m1ZX3'
      };

      const [questionsResponse, statsResponse] = await Promise.all([
        axios.get(`${API}/admin/questions`, { auth }),
        axios.get(`${API}/admin/stats`, { auth })
      ]);

      setQuestions(questionsResponse.data);
      setStats(statsResponse.data);
    } catch (error) {
      console.error('Error fetching data:', error);
      if (error.response?.status === 401) {
        onLogout();
      }
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    onLogout();
  };

  // Filter questions based on search and filters
  const filteredQuestions = questions.filter(question => {
    const matchesSearch = 
      question.first_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      question.last_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
      question.email.toLowerCase().includes(searchTerm.toLowerCase()) ||
      question.question.toLowerCase().includes(searchTerm.toLowerCase());
    
    const matchesRegion = !regionFilter || regionFilter === 'all' || question.region === regionFilter;
    const matchesCategory = !categoryFilter || categoryFilter === 'all' || question.category === categoryFilter;
    
    return matchesSearch && matchesRegion && matchesCategory;
  });

  // Pagination
  const totalPages = Math.ceil(filteredQuestions.length / itemsPerPage);
  const startIndex = (currentPage - 1) * itemsPerPage;
  const endIndex = startIndex + itemsPerPage;
  const currentQuestions = filteredQuestions.slice(startIndex, endIndex);

  // Get unique regions and categories for filters
  const regions = [...new Set(questions.map(q => q.region))];
  const categories = [...new Set(questions.map(q => q.category))];

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString('ru-RU');
  };

  const getCorrectAnswerText = (question, correctAnswer) => {
    switch(correctAnswer) {
      case 'a': return question.answer_a;
      case 'b': return question.answer_b;
      case 'c': return question.answer_c;
      case 'd': return question.answer_d;
      default: return correctAnswer;
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-indigo-50 flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 border-4 border-blue-600 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-gray-600">Загрузка данных...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-indigo-50">
      {/* Header */}
      <header className="bg-white/80 backdrop-blur-sm border-b border-gray-200 sticky top-0 z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <div className="w-10 h-10 bg-gradient-to-r from-blue-600 to-indigo-600 rounded-xl flex items-center justify-center">
                <BarChart3 className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-gray-900">QuizIQ Admin Panel</h1>
                <p className="text-gray-600">Управление вопросами и контентом</p>
              </div>
            </div>
            <Button 
              onClick={handleLogout}
              variant="outline"
              className="flex items-center space-x-2 hover:bg-red-50 hover:border-red-200 hover:text-red-700"
            >
              <LogOut className="w-4 h-4" />
              <span>Выйти</span>
            </Button>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <Card className="bg-gradient-to-r from-blue-500 to-blue-600 text-white">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-blue-100 text-sm font-medium">Всего вопросов</p>
                  <p className="text-3xl font-bold">{stats.total_questions || 0}</p>
                </div>
                <Users className="w-10 h-10 text-blue-200" />
              </div>
            </CardContent>
          </Card>

          <Card className="bg-gradient-to-r from-indigo-500 to-indigo-600 text-white">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-indigo-100 text-sm font-medium">Регионов</p>
                  <p className="text-3xl font-bold">{regions.length}</p>
                </div>
                <MapPin className="w-10 h-10 text-indigo-200" />
              </div>
            </CardContent>
          </Card>

          <Card className="bg-gradient-to-r from-purple-500 to-purple-600 text-white">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-purple-100 text-sm font-medium">Категорий</p>
                  <p className="text-3xl font-bold">{categories.length}</p>
                </div>
                <Tag className="w-10 h-10 text-purple-200" />
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Filters */}
        <Card className="mb-6">
          <CardContent className="p-6">
            <div className="flex flex-col md:flex-row gap-4">
              <div className="flex-1">
                <div className="relative">
                  <Search className="absolute left-3 top-3 w-4 h-4 text-gray-400" />
                  <Input
                    placeholder="Поиск по имени, email или тексту вопроса..."
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                    className="pl-10"
                  />
                </div>
              </div>
              <Select value={regionFilter || undefined} onValueChange={(value) => setRegionFilter(value || '')}>
                <SelectTrigger className="w-full md:w-48">
                  <SelectValue placeholder="Фильтр по региону" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">Все регионы</SelectItem>
                  {regions.map(region => (
                    <SelectItem key={region} value={region}>{region}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <Select value={categoryFilter || undefined} onValueChange={(value) => setCategoryFilter(value || '')}>
                <SelectTrigger className="w-full md:w-48">
                  <SelectValue placeholder="Фильтр по категории" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">Все категории</SelectItem>
                  {categories.map(category => (
                    <SelectItem key={category} value={category}>{category}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </CardContent>
        </Card>

        {/* Questions Table */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Filter className="w-5 h-5" />
              <span>Данные вопросов ({filteredQuestions.length})</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <div className="space-y-4">
                {currentQuestions.map((question, index) => (
                  <div key={question.id} className="border border-gray-200 rounded-lg p-6 bg-white hover:shadow-md transition-shadow">
                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                      {/* Left Column */}
                      <div className="space-y-4">
                        <div className="flex items-center space-x-4">
                          <Badge variant="outline" className="text-xs">
                            #{startIndex + index + 1}
                          </Badge>
                          <Badge className="bg-blue-100 text-blue-800">
                            {question.region}
                          </Badge>
                          <Badge variant="outline" className="text-xs">
                            {question.category}
                          </Badge>
                        </div>
                        
                        <div className="space-y-2">
                          <div className="flex space-x-4">
                            <div className="flex-1">
                              <p className="text-sm font-medium text-gray-700">Имя:</p>
                              <p className="text-gray-900">{question.first_name}</p>
                            </div>
                            <div className="flex-1">
                              <p className="text-sm font-medium text-gray-700">Фамилия:</p>
                              <p className="text-gray-900">{question.last_name}</p>
                            </div>
                          </div>
                          <div>
                            <p className="text-sm font-medium text-gray-700">Email:</p>
                            <p className="text-gray-900 text-sm">{question.email}</p>
                          </div>
                          <div>
                            <p className="text-sm font-medium text-gray-700">Телефон:</p>
                            <p className="text-gray-900">{question.phone}</p>
                          </div>
                          <div>
                            <p className="text-sm font-medium text-gray-700">Регион:</p>
                            <p className="text-gray-900">{question.region}</p>
                          </div>
                          <div>
                            <p className="text-sm font-medium text-gray-700">Категория:</p>
                            <p className="text-gray-900">{question.category}</p>
                          </div>
                        </div>
                      </div>

                      {/* Right Column */}
                      <div className="space-y-4">
                        <div>
                          <p className="text-sm font-medium text-gray-700 mb-2">Вопрос:</p>
                          <p className="text-gray-900 bg-gray-50 p-3 rounded-lg text-sm">
                            {question.question}
                          </p>
                        </div>
                        
                        <div className="grid grid-cols-2 gap-2 text-xs">
                          <div className="bg-gray-50 p-2 rounded">
                            <span className="font-medium">A:</span> {question.answer_a}
                          </div>
                          <div className="bg-gray-50 p-2 rounded">
                            <span className="font-medium">B:</span> {question.answer_b}
                          </div>
                          <div className="bg-gray-50 p-2 rounded">
                            <span className="font-medium">C:</span> {question.answer_c}
                          </div>
                          <div className="bg-gray-50 p-2 rounded">
                            <span className="font-medium">D:</span> {question.answer_d}
                          </div>
                        </div>
                        
                        <div className="flex items-center justify-between">
                          <div>
                            <p className="text-sm font-medium text-gray-700">Правильный ответ:</p>
                            <Badge className="bg-green-100 text-green-800 mt-1">
                              {question.correct_answer.toUpperCase()}: {getCorrectAnswerText(question, question.correct_answer)}
                            </Badge>
                          </div>
                          <div className="text-right">
                            <p className="text-xs text-gray-500 flex items-center">
                              <Clock className="w-3 h-3 mr-1" />
                              {formatDate(question.timestamp)}
                            </p>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Pagination */}
            {totalPages > 1 && (
              <div className="flex items-center justify-between mt-6 pt-4 border-t">
                <p className="text-sm text-gray-700">
                  Показано {startIndex + 1}-{Math.min(endIndex, filteredQuestions.length)} из {filteredQuestions.length} записей
                </p>
                <div className="flex items-center space-x-2">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setCurrentPage(prev => Math.max(prev - 1, 1))}
                    disabled={currentPage === 1}
                  >
                    <ChevronLeft className="w-4 h-4" />
                  </Button>
                  
                  <div className="flex items-center space-x-1">
                    {Array.from({ length: totalPages }, (_, i) => i + 1)
                      .filter(page => 
                        page === 1 || 
                        page === totalPages || 
                        Math.abs(page - currentPage) <= 1
                      )
                      .map((page, index, array) => (
                        <React.Fragment key={page}>
                          {index > 0 && array[index - 1] !== page - 1 && (
                            <span className="px-2 text-gray-500">...</span>
                          )}
                          <Button
                            variant={currentPage === page ? "default" : "outline"}
                            size="sm"
                            onClick={() => setCurrentPage(page)}
                            className="w-8 h-8 p-0"
                          >
                            {page}
                          </Button>
                        </React.Fragment>
                      ))
                    }
                  </div>
                  
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => setCurrentPage(prev => Math.min(prev + 1, totalPages))}
                    disabled={currentPage === totalPages}
                  >
                    <ChevronRight className="w-4 h-4" />
                  </Button>
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default Dashboard;